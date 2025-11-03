# --- FINALE VERSION MIT UPDATE-CHECKER (v1.1 - Discord Fix) ---
"""
Hauptanwendungsdatei für das Starkins Hub Projekt V2.

Diese Datei erstellt das QMainWindow, die linke Navigationsleiste
und das QStackedWidget, um zwischen den verschiedenen Tool-Seiten
zu wechseln.

Sie startet auch alle Hintergrund-Worker (wie Minecraft, Discord, Update)
in QThreads.
"""

import sys
import config  # Importiert unsere config.py
import subprocess  # Für den Updater
import os  # Für den Updater

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLabel, QFrame
)
# (Tippfehler korrigiert: PyQt66 -> PyQt6)
from PyQt6.QtCore import Qt, QThread, pyqtSlot
from PyQt6.QtGui import QIcon

# Importiert unsere benutzerdefinierten Widgets
# (Stelle sicher, dass die V2-Version mit show_question geladen ist!)
from custom_widgets import GlassButton, GlassPageWidget, GlassMessageBox

# --- Seiten-Imports ---
from better_aim_tool import BetterAimPage
from minecraft_page import MinecraftPage
from discord_page import DiscordPage

# --- Worker-Imports ---
from minecraft_worker import MinecraftWorker
from discord_bot import DiscordBotThread
from update_checker import UpdateWorker


class MainWindow(QMainWindow):
    """
    Das Hauptfenster der Anwendung.
    Enthält die Navigation und das QStackedWidget.
    """

    def __init__(self):
        super().__init__()

        # --- Fenstereinstellungen ---
        self.setWindowTitle(f"{config.APP_NAME} v{config.APP_VERSION}")
        self.setGeometry(100, 100, 1000, 700)  # Startgröße (Breite, Höhe)

        # Globales Stylesheet
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: #1a0033; /* Sehr dunkles Lila */
            }}
            #Navigationsleiste {{
                background-color: rgba(30, 0, 60, 0.8);
                border-right: 1px solid {config.GLASS_BORDER_COLOR};
            }}
            #NavTitel {{
                color: white;
                font-size: 20px;
                font-weight: bold;
                padding: 10px;
            }}
            #Trennlinie {{
                background-color: {config.GLASS_BORDER_COLOR};
            }}
        """)

        # --- Haupt-Layout ---
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # 1. Linke Navigationsleiste
        nav_widget = self.create_navigation_bar()
        main_layout.addWidget(nav_widget, 0)

        # 2. Rechter Inhaltsbereich (QStackedWidget)
        self.stackedWidget = QStackedWidget(self)
        main_layout.addWidget(self.stackedWidget, 1)

        # --- Zentrales Widget ---
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # --- Seiten und Navigation einrichten ---
        self.setup_pages_and_navigation()

        # --- Hintergrund-Worker starten ---
        self.start_minecraft_worker()
        self.start_discord_bot()
        self.start_update_checker()

    def create_navigation_bar(self):
        """
        Erstellt das linke Navigations-Widget (die Seitenleiste).
        """
        nav_widget = QWidget()
        nav_widget.setObjectName("Navigationsleiste")
        nav_widget.setFixedWidth(200)

        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(10, 10, 10, 10)
        nav_layout.setSpacing(10)

        # Titel
        title_label = QLabel(config.APP_NAME)
        title_label.setObjectName("NavTitel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nav_layout.addWidget(title_label)

        # Trennlinie
        line = QFrame()
        line.setObjectName("Trennlinie")
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setFixedHeight(1)
        nav_layout.addWidget(line)

        # --- Navigations-Buttons ---
        self.nav_button_page_1 = GlassButton("BetterAim Tool")
        nav_layout.addWidget(self.nav_button_page_1)

        self.nav_button_page_2 = GlassButton("Discord Status")
        nav_layout.addWidget(self.nav_button_page_2)

        self.nav_button_page_3 = GlassButton("Minecraft Server")
        nav_layout.addWidget(self.nav_button_page_3)

        nav_layout.addStretch()

        # Versions-Label
        version_label = QLabel(f"Version {config.APP_VERSION}")
        version_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nav_layout.addWidget(version_label)

        return nav_widget

    def setup_pages_and_navigation(self):
        """
        Erstellt die Seiten-Widgets, fügt sie zum StackedWidget hinzu
        und verbindet die Navigations-Buttons.
        """

        # --- Schritt 1: Seiten-Instanzen erstellen ---
        self.better_aim_page = BetterAimPage()
        self.discord_page = DiscordPage()
        self.minecraft_page = MinecraftPage()

        # --- Schritt 2: Seiten zum StackedWidget hinzufügen ---
        self.stackedWidget.addWidget(self.better_aim_page)  # Index 0
        self.stackedWidget.addWidget(self.discord_page)  # Index 1
        self.stackedWidget.addWidget(self.minecraft_page)  # Index 2

        # --- Schritt 3: Nav-Buttons verbinden ---
        self.nav_button_page_1.clicked.connect(lambda: self.switch_page(0))
        self.nav_button_page_2.clicked.connect(lambda: self.switch_page(1))
        self.nav_button_page_3.clicked.connect(lambda: self.switch_page(2))

        # --- Schritt 4: Standardseite festlegen ---
        self.switch_page(0)

    def switch_page(self, page_index):
        """
        Wechselt die aktuell angezeigte Seite im QStackedWidget.
        """
        print(f"[Debug] Wechsle zu Seite mit Index: {page_index}")
        self.stackedWidget.setCurrentIndex(page_index)

    # --- Worker-Start-Methoden ---

    def start_minecraft_worker(self):
        """
        Erstellt den QThread und den MinecraftWorker, verbindet
        die Signale/Slots und startet den Thread.
        """
        print("[Main] Starte Minecraft-Worker-Thread...")

        self.mc_thread = QThread()
        self.mc_thread.setObjectName("MinecraftThread")
        self.mc_worker = MinecraftWorker()
        self.mc_worker.moveToThread(self.mc_thread)

        # Signale verbinden
        self.mc_thread.started.connect(self.mc_worker.start_worker)
        self.mc_worker.status_updated.connect(self.minecraft_page.update_status_slot)
        self.mc_worker.player_list_updated.connect(self.minecraft_page.update_player_list_slot)
        self.mc_worker.error_occurred.connect(self.minecraft_page.error_slot)

        # Aufräumen
        self.mc_thread.finished.connect(self.mc_worker.deleteLater)
        self.mc_thread.finished.connect(self.mc_thread.deleteLater)

        self.mc_thread.start()

    def start_discord_bot(self):
        """
        Erstellt den DiscordBotThread und startet ihn.
        """
        print("[Main] Starte Discord-Bot-Thread...")

        # WICHTIG: self. davor, damit der Thread nicht
        # vom Garbage Collector gelöscht wird.
        self.discord_thread = DiscordBotThread()
        self.discord_thread.setObjectName("DiscordThread")

        # --- KORRIGIERTER ABSCHNITT ---
        # Verbinde die Signale des Workers mit den Slots der UI-Seite
        # (Die Slot-Namen müssen exakt mit denen in discord_page.py übereinstimmen)
        self.discord_thread.bot_ready.connect(self.discord_page.update_bot_status_slot)
        self.discord_thread.bot_failed.connect(self.discord_page.bot_failed_slot)
        self.discord_thread.member_count_updated.connect(self.discord_page.update_member_count_slot)
        self.discord_thread.voice_channels_updated.connect(self.discord_page.update_voice_list_slot)
        self.discord_thread.news_message_received.connect(self.discord_page.update_news_feed_slot)
        # --- ENDE KORREKTUR ---

        # Thread starten
        self.discord_thread.start()  # Ruft die run()-Methode im Thread auf

    # --- METHODEN FÜR UPDATE-CHECKER ---
    def start_update_checker(self):
        """
        Startet den UpdateWorker in einem QThread.
        """
        print("[Main] Starte Update-Checker-Thread...")

        self.update_thread = QThread()
        self.update_thread.setObjectName("UpdateThread")
        self.update_worker = UpdateWorker()
        self.update_worker.moveToThread(self.update_thread)

        # Signale verbinden
        self.update_thread.started.connect(self.update_worker.check_for_updates)
        self.update_worker.update_available.connect(self.update_available_slot)
        self.update_worker.no_update_available.connect(self.update_finished_slot)
        self.update_worker.error_occurred.connect(self.update_finished_slot)

        # Aufräumen (Worker löscht sich selbst, wenn 'finished' gesendet wird)
        self.update_worker.finished.connect(self.update_thread.quit)
        self.update_worker.finished.connect(self.update_worker.deleteLater)
        self.update_thread.finished.connect(self.update_thread.deleteLater)

        self.update_thread.start()

    @pyqtSlot(str, str)
    def update_available_slot(self, new_version, release_notes):
        """
        Slot, der aufgerufen wird, wenn eine neue Version gefunden wurde.
        Zeigt ein Pop-up an.
        """
        print(f"[Update] Neue Version gefunden: {new_version}")

        # Benutze unsere neue 'show_question'-MessageBox
        user_response = GlassMessageBox.show_question(
            "Update verfügbar!",
            f"Eine neue Version ({new_version}) ist verfügbar.\n"
            f"Möchtest du sie jetzt herunterladen und installieren?\n\n"
            f"Neuerungen:\n{release_notes}",
            self  # Elternfenster
        )

        if user_response:
            # Benutzer hat "Ja" geklickt
            print("[Update] Benutzer hat 'Ja' geklickt. Starte Updater...")
            self.start_updater_process()
        else:
            # Benutzer hat "Nein" geklickt
            print("[Update] Benutzer hat 'Nein' geklickt.")

    @pyqtSlot()
    def update_finished_slot(self):
        """
        Slot, der aufgerufen wird, wenn der Check beendet ist (egal ob Fehler
        oder kein Update). Wird nur für Debugging-Zwecke geloggt.
        """
        print("[Update] Update-Check beendet.")

    def start_updater_process(self):
        """
        Versucht, 'updater.bat' zu starten und die Haupt-App zu schließen.
        """
        updater_path = "updater.bat"

        if not os.path.exists(updater_path):
            print(f"[Fehler] '{updater_path}' nicht gefunden!")
            GlassMessageBox.show(
                "Update-Fehler",
                f"Die Datei '{updater_path}' wurde nicht im "
                f"Programmverzeichnis gefunden und kann nicht gestartet werden.",
                self
            )
            return

        try:
            # Starte die .bat-Datei als separaten Prozess
            # Popen blockiert nicht, die App kann sich sofort schließen
            print(f"[Main] Starte {updater_path}...")
            subprocess.Popen([updater_path])

            # Schließe die Hauptanwendung
            print("[Main] Schließe Hauptanwendung, um Update zu ermöglichen...")
            self.close()

        except Exception as e:
            print(f"[Fehler] Updater konnte nicht gestartet werden: {e}")
            GlassMessageBox.show(
                "Update-Fehler",
                f"Ein Fehler ist beim Starten des Updaters aufgetreten:\n{e}",
                self
            )

    # --- ENDE UPDATE-CHECKER METHODEN ---

    def closeEvent(self, event):
        """
        Wird aufgerufen, wenn das Fenster geschlossen wird.
        Stoppt alle Hintergrund-Threads.
        """
        print("[Main] Schließe Anwendung. Stoppe Hintergrund-Threads...")

        # 1. Minecraft-Thread anhalten
        if hasattr(self, 'mc_thread') and self.mc_thread.isRunning():
            self.mc_worker.stop_worker()  # Stoppt den Timer im Worker
            self.mc_thread.quit()
            self.mc_thread.wait(1000)
            print("[Main] Minecraft-Thread gestoppt.")

        # 2. Discord-Thread anhalten
        if hasattr(self, 'discord_thread') and self.discord_thread.isRunning():
            # Die run()-Methode des Discord-Threads (logout_bot) aufrufen
            # QMetaObject.invokeMethod ruft es sicher im richtigen Thread auf
            self.discord_thread.logout_bot()
            self.discord_thread.quit()
            self.discord_thread.wait(2000)  # Gib Discord 2 Sek Zeit für den Logout
            print("[Main] Discord-Thread gestoppt.")

        # 3. Update-Thread anhalten (sollte meist schon fertig sein)
        if hasattr(self, 'update_thread') and self.update_thread.isRunning():
            self.update_thread.quit()
            self.update_thread.wait(500)
            print("[Main] Update-Thread gestoppt.")

        print("[Main] Alle Threads beendet. Schließe.")
        event.accept()  # Schließvorgang akzeptieren

    def create_placeholder_page(self, title):
        """(Temporäre Funktion) Erstellt eine Platzhalter-Seite."""
        # (Wird nicht mehr verwendet, da alle Seiten implementiert sind,
        # aber wir lassen es für alle Fälle drin)
        page = GlassPageWidget()
        layout = QVBoxLayout(page)
        label = QLabel(f"Dies ist die Platzhalter-Seite für:\n\n{title}")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(label)
        return page


# --- Start der Anwendung ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())