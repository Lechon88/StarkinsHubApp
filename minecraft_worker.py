"""
Enthält den 'Minecraft Status' Worker für das Starkins Hub Projekt V2.

Dieser Worker (QObject) wird in einen QThread verschoben, um
regelmäßig den Status des Minecraft-Servers abzufragen,
ohne die Haupt-UI einzufrieren.
"""

import config
from PyQt6.QtCore import pyqtSignal, QObject, QTimer, pyqtSlot

# --- KORRIGIERTER IMPORT ---
# Versuchen, die korrekte Klasse 'JavaServer' von mcstatus zu importieren
try:
    from mcstatus import JavaServer
except ImportError:
    print("=" * 50)
    print("Fehler: 'mcstatus' Bibliothek nicht gefunden.")
    print("Bitte installieren Sie sie mit: pip install mcstatus")
    print("Der Minecraft-Worker wird nicht funktionieren.")
    print("=" * 50)
    JavaServer = None  # Verhindert Absturz, falls nicht installiert


class MinecraftWorker(QObject):
    """
    Worker, der in einem separaten Thread läuft, um den MC-Server zu pingen.
    """

    # --- Signale ---
    # Signal 1: Status ist OK
    # (Spieler online, Spieler max, Latenz, Version)
    status_updated = pyqtSignal(int, int, float, str)

    # Signal 2: Spielerliste ist OK
    # (Liste der Spielernamen)
    player_list_updated = pyqtSignal(list)

    # Signal 3: Ein Fehler ist aufgetreten
    # (Fehlermeldung)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.server_ip = config.MINECRAFT_SERVER_IP
        self.server_port = config.MINECRAFT_SERVER_PORT
        self.server = None
        self.timer = None
        self._is_running = False

        if JavaServer:  # Nur fortfahren, wenn der Import erfolgreich war
            # Server-Instanz vorbereiten
            try:
                # 'lookup' ist schnell und löst nur die Adresse auf
                # Die eigentliche Verbindung passiert erst in check_server_status
                self.server = JavaServer.lookup(f"{self.server_ip}:{self.server_port}")
            except Exception as e:
                print(f"[MC Worker] Fehler beim Nachschlagen des Servers: {e}")
                self.server = None  # Sicherstellen, dass der Worker nicht startet

    @pyqtSlot()
    def start_worker(self):
        """
        Startet den Timer, wenn der Worker in den Thread verschoben wurde.
        """
        if not JavaServer or not self.server:
            print(
                "[MC Worker] Worker kann nicht gestartet werden (Bibliothek fehlt oder Server-Lookup fehlgeschlagen).")
            return

        print("[MC Worker] Worker wird im Thread gestartet...")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_server_status)
        self.timer.start(30000)  # 30 Sekunden Intervall
        self._is_running = True

        # Sofortige erste Prüfung beim Start
        self.check_server_status()

    @pyqtSlot()
    def stop_worker(self):
        """
        Stoppt den Timer.
        """
        if self.timer and self._is_running:
            print("[MC Worker] Worker wird gestoppt...")
            self.timer.stop()
            self._is_running = False

    @pyqtSlot()
    def check_server_status(self):
        """
        Die Hauptfunktion, die den Server pingt und die Signale aussendet.
        """
        if not self._is_running or not self.server:
            return

        try:
            # --- Status-Ping (schnell) ---
            # status() kombiniert Ping und grundlegende Infos
            status = self.server.status()

            # Signal 1 aussenden
            self.status_updated.emit(
                status.players.online,
                status.players.max,
                status.latency,
                status.version.name
            )

            # --- Spielerlisten-Abfrage (kann länger dauern) ---
            # Wir verwenden query(), da dies oft die Spielerliste liefert
            # 'status.players.sample' ist oft unzuverlässig oder leer
            try:
                query = self.server.query()
                player_names = sorted(query.players.names)
                # Signal 2 aussenden
                self.player_list_updated.emit(player_names)

            except Exception as query_error:
                # Query ist oft deaktiviert. Das ist kein kritischer Fehler.
                # Wir senden einfach eine leere Liste.
                # print(f"[MC Worker] Query fehlgeschlagen (normal): {query_error}")
                self.player_list_updated.emit([])  # Leere Liste senden

        except Exception as e:
            # Server ist wahrscheinlich offline oder IP/Port ist falsch
            # print(f"[MC Worker] Fehler bei Status-Prüfung: {e}")
            # Signal 3 aussenden
            self.error_occurred.emit("Offline")

