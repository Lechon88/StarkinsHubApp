"""
Enthält die 'BetterAim Tool' Seite für das Starkins Hub Projekt V2.

Diese Datei definiert die UI (eine GlassPageWidget-Unterklasse)
und die gesamte Logik für das Tool, einschließlich pynput-Listener,
ctypes-Maussteuerung und den HTTP-Server.
"""

import config
import threading
import ctypes
import http.server
import socketserver
from pynput import keyboard

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel,
    QGridLayout, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject

# Importiert unsere benutzerdefinierten Widgets
from custom_widgets import GlassPageWidget, GlassButton, GlassMessageBox


# --- Worker-Klasse für pynput Listener ---
# Wir kapseln die Logik in einem QObject, damit wir
# thread-sicher Signale an die GUI senden können.

class BetterAimLogic(QObject):
    """
    Diese Klasse kapselt die gesamte Logik (pynput, ctypes),
    um sie von der UI zu trennen. Sie sendet Signale an die UI.
    """

    # Signale, die an die GUI gesendet werden
    status_aim_changed = pyqtSignal(bool)
    status_trigger_changed = pyqtSignal(bool)
    status_http_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        # Aktuelle Tastenbelegungen
        self.aim_key_str = config.DEFAULT_AIM_KEY
        self.trigger_key_str = config.DEFAULT_TRIGGER_KEY

        self.aim_key = self.parse_key_string(self.aim_key_str)
        self.trigger_key = self.parse_key_string(self.trigger_key_str)

        # Status-Flags
        self.is_aim_active = False
        self.is_trigger_active = False
        self.is_running = False

        # pynput Listener-Objekt
        self.keyboard_listener = None

        # HTTP-Server-Thread
        self.http_server_thread = None
        self.http_server = None

    def parse_key_string(self, key_str):
        """Wandelt einen String (z.B. 'alt_l' oder 'a') in ein pynput-Key-Objekt um."""
        try:
            # Versucht, ob es eine spezielle Taste ist (z.B. Key.alt_l)
            return getattr(keyboard.Key, key_str)
        except AttributeError:
            # Ansonsten ist es ein normaler Buchstabe/Zeichen
            return keyboard.KeyCode.from_char(key_str)

    def start_listeners(self):
        """Startet die pynput-Listener für Aim- und Trigger-Key."""
        if self.is_running:
            return  # Läuft schon

        self.is_running = True

        # pynput.Listener läuft in seinem eigenen Thread
        self.keyboard_listener = keyboard.Listener(
            on_press=self.on_key_press,
            on_release=self.on_key_release
        )
        self.keyboard_listener.start()
        print("[BetterAim] Listener gestartet.")

    def stop_listeners(self):
        """Stoppt die pynput-Listener."""
        if not self.is_running:
            return

        if self.keyboard_listener:
            self.keyboard_listener.stop()  # Stoppt den Listener-Thread
            self.keyboard_listener = None

        self.is_running = False
        self.is_aim_active = False
        self.is_trigger_active = False

        # Status an UI senden
        self.status_aim_changed.emit(False)
        self.status_trigger_changed.emit(False)
        print("[BetterAim] Listener gestoppt.")

    def on_key_press(self, key):
        if not self.is_running:
            return

        if key == self.aim_key:
            if not self.is_aim_active:
                self.is_aim_active = True
                self.status_aim_changed.emit(True)
                # Hier würde die ctypes-Logik starten (z.B. in einem eigenen Thread)
                # threading.Thread(target=self.aim_loop, daemon=True).start()

        if key == self.trigger_key:
            if not self.is_trigger_active:
                self.is_trigger_active = True
                self.status_trigger_changed.emit(True)
                # Hier würde die Trigger-Logik starten
                # threading.Thread(target=self.trigger_loop, daemon=True).start()

    def on_key_release(self, key):
        if not self.is_running:
            return

        if key == self.aim_key:
            if self.is_aim_active:
                self.is_aim_active = False
                self.status_aim_changed.emit(False)

        if key == self.trigger_key:
            if self.is_trigger_active:
                self.is_trigger_active = False
                self.status_trigger_changed.emit(False)

    # --- HTTP Server Logic ---
    def start_http_server(self):
        """Startet den HTTP-Server in einem eigenen Thread."""
        if self.http_server_thread:
            return  # Läuft schon

        try:
            Handler = http.server.SimpleHTTPRequestHandler
            # Wir binden an 127.0.0.1, um nur lokale Anfragen zu erlauben
            self.http_server = socketserver.TCPServer(
                ("127.0.0.1", config.HTTP_SERVER_PORT),
                Handler
            )

            self.http_server_thread = threading.Thread(
                target=self.http_server.serve_forever,
                daemon=True
            )
            self.http_server_thread.start()

            status_msg = f"Läuft auf 127.0.0.1:{config.HTTP_SERVER_PORT}"
            self.status_http_changed.emit(status_msg)
            print(f"[BetterAim] HTTP Server gestartet: {status_msg}")

        except Exception as e:
            error_msg = f"Fehler: {e}"
            self.status_http_changed.emit(error_msg)
            print(f"[BetterAim] HTTP Server Fehler: {e}")
            self.http_server = None
            self.http_server_thread = None

    def stop_http_server(self):
        """Stoppt den HTTP-Server."""
        if self.http_server and self.http_server_thread:
            self.http_server.shutdown()  # Beendet serve_forever
            self.http_server_thread.join()  # Wartet auf Thread-Ende
            self.http_server = None
            self.http_server_thread = None

            self.status_http_changed.emit("Gestoppt")
            print("[BetterAim] HTTP Server gestoppt.")

    def update_aim_key(self, new_key_str):
        """Aktualisiert die Aim-Taste."""
        self.aim_key_str = new_key_str
        self.aim_key = self.parse_key_string(new_key_str)
        print(f"[BetterAim] Aim Key gesetzt auf: {self.aim_key}")

    def update_trigger_key(self, new_key_str):
        """Aktualisiert die Trigger-Taste."""
        self.trigger_key_str = new_key_str
        self.trigger_key = self.parse_key_string(new_key_str)
        print(f"[BetterAim] Trigger Key gesetzt auf: {self.trigger_key}")


# --- Die UI-Seite ---

class BetterAimPage(GlassPageWidget):
    """
    Definiert die UI für die "BetterAim Tool"-Seite.
    Erbt von GlassPageWidget, um das Glas-Design zu erhalten.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        # --- 1. Logik-Kern initialisieren ---
        self.logic = BetterAimLogic()
        self.key_capture_listener = None  # Für die Tastenzuweisung

        # --- 2. UI-Layout erstellen ---
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Titel
        title_label = QLabel("BetterAim Tool V2")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; padding-bottom: 10px;")
        main_layout.addWidget(title_label)

        # --- Haupt-Grid für Steuerung ---
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)

        # --- Status-Anzeigen ---
        self.status_aim_label = self.create_status_label("Aim-Bot:")
        self.status_trigger_label = self.create_status_label("Trigger-Bot:")

        grid_layout.addWidget(self.status_aim_label, 0, 0)
        grid_layout.addWidget(self.status_trigger_label, 1, 0)

        self.status_aim_value = self.create_status_value("Deaktiviert")
        self.status_trigger_value = self.create_status_value("Deaktiviert")

        grid_layout.addWidget(self.status_aim_value, 0, 1)
        grid_layout.addWidget(self.status_trigger_value, 1, 1)

        # --- Tastenbelegung ---
        grid_layout.addWidget(QLabel("Aim-Taste:"), 0, 2)
        self.aim_key_button = GlassButton(self.logic.aim_key_str)
        self.aim_key_button.clicked.connect(
            lambda: self.start_key_capture(self.logic.update_aim_key, self.aim_key_button)
        )
        grid_layout.addWidget(self.aim_key_button, 0, 3)

        grid_layout.addWidget(QLabel("Trigger-Taste:"), 1, 2)
        self.trigger_key_button = GlassButton(self.logic.trigger_key_str)
        self.trigger_key_button.clicked.connect(
            lambda: self.start_key_capture(self.logic.update_trigger_key, self.trigger_key_button)
        )
        grid_layout.addWidget(self.trigger_key_button, 1, 3)

        # Spalte 4 (Spacer)
        grid_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum), 0, 4)
        grid_layout.setColumnStretch(4, 1)

        main_layout.addLayout(grid_layout)

        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))

        # --- Haupt-Steuerknöpfe ---
        button_layout = QHBoxLayout()
        self.start_button = GlassButton("Start Tool")
        self.start_button.clicked.connect(self.start_tool)
        button_layout.addWidget(self.start_button)

        self.stop_button = GlassButton("Stop Tool")
        self.stop_button.clicked.connect(self.stop_tool)
        self.stop_button.setEnabled(False)  # Am Anfang deaktiviert
        button_layout.addWidget(self.stop_button)

        main_layout.addLayout(button_layout)

        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))

        # --- HTTP-Server-Sektion ---
        http_layout = QHBoxLayout()
        self.http_start_button = GlassButton("Start HTTP Server")
        self.http_start_button.clicked.connect(self.logic.start_http_server)
        http_layout.addWidget(self.http_start_button)

        self.http_stop_button = GlassButton("Stop HTTP Server")
        self.http_stop_button.clicked.connect(self.logic.stop_http_server)
        http_layout.addWidget(self.http_stop_button)

        self.http_status_label = QLabel("Status: Gestoppt")
        self.http_status_label.setStyleSheet("padding-left: 10px;")
        http_layout.addWidget(self.http_status_label)
        http_layout.addStretch()

        main_layout.addLayout(http_layout)

        # Spacer am Ende
        main_layout.addStretch()

        # --- 3. Signale verbinden ---
        self.logic.status_aim_changed.connect(self.update_aim_status)
        self.logic.status_trigger_changed.connect(self.update_trigger_status)
        self.logic.status_http_changed.connect(self.update_http_status)

    def create_status_label(self, text):
        """Helper: Erstellt ein Label für 'Status:'"""
        label = QLabel(text)
        label.setStyleSheet("font-size: 16px; font-weight: bold;")
        return label

    def create_status_value(self, text):
        """Helper: Erstellt ein Label für 'Aktiviert/Deaktiviert'"""
        label = QLabel(text)
        label.setStyleSheet(self.get_status_style(False))
        return label

    def get_status_style(self, is_active):
        """Gibt den CSS-Stil für den Status zurück (Rot/Grün)"""
        if is_active:
            return "font-size: 16px; font-weight: bold; color: #4CAF50; /* Grün */"
        else:
            return "font-size: 16px; font-weight: bold; color: #F44336; /* Rot */"

    # --- Slots für UI-Updates ---

    def update_aim_status(self, is_active):
        """Wird vom Signal 'status_aim_changed' aufgerufen."""
        text = "Aktiviert" if is_active else "Deaktiviert"
        self.status_aim_value.setText(text)
        self.status_aim_value.setStyleSheet(self.get_status_style(is_active))

    def update_trigger_status(self, is_active):
        """Wird vom Signal 'status_trigger_changed' aufgerufen."""
        text = "Aktiviert" if is_active else "Deaktiviert"
        self.status_trigger_value.setText(text)
        self.status_trigger_value.setStyleSheet(self.get_status_style(is_active))

    def update_http_status(self, status_text):
        """Wird vom Signal 'status_http_changed' aufgerufen."""
        self.http_status_label.setText(f"Status: {status_text}")

    # --- Slots für Steuerknöpfe ---

    def start_tool(self):
        self.logic.start_listeners()
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.aim_key_button.setEnabled(False)  # Tasten nicht änderbar während Betrieb
        self.trigger_key_button.setEnabled(False)
        GlassMessageBox.show("Tool gestartet",
                             "BetterAim-Listener sind jetzt aktiv.", self)

    def stop_tool(self):
        self.logic.stop_listeners()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.aim_key_button.setEnabled(True)
        self.trigger_key_button.setEnabled(True)

    # --- Logik zur Tastenerkennung ---

    def start_key_capture(self, callback_function, button_to_update):
        """
        Startet einen temporären Listener, um die nächste Taste abzufangen.
        """
        # Stoppt den vorherigen Capture-Listener, falls einer läuft
        if self.key_capture_listener:
            self.key_capture_listener.stop()

        button_to_update.setText("...")

        # Alle Tasten-Buttons deaktivieren, um Konflikte zu vermeiden
        self.aim_key_button.setEnabled(False)
        self.trigger_key_button.setEnabled(False)

        # Der Listener läuft in einem eigenen Thread, um die GUI nicht zu blockieren
        self.key_capture_listener = keyboard.Listener(
            on_press=lambda key: self.on_key_captured(key, callback_function, button_to_update)
        )
        self.key_capture_listener.start()

    def on_key_captured(self, key, callback_function, button_to_update):
        """
        Wird aufgerufen, sobald eine Taste gedrückt wurde.
        """
        key_str = ""
        try:
            # Versuchen, den Namen einer Spezialtaste zu bekommen (z.B. 'alt_l')
            key_str = key.name
        except AttributeError:
            # Ansonsten ist es ein normaler Buchstabe/Zeichen
            key_str = key.char

        if key_str:
            # Die Logik-Klasse mit dem neuen String aktualisieren
            callback_function(key_str)

            # Den Button-Text aktualisieren
            button_to_update.setText(key_str)

        # Buttons wieder aktivieren
        self.aim_key_button.setEnabled(True)
        self.trigger_key_button.setEnabled(True)

        # WICHTIG: Den temporären Listener stoppen
        self.key_capture_listener.stop()
        self.key_capture_listener = None

        # 'return False' stoppt den pynput-Listener von seinem eigenen Thread aus
        return False


# --- (main.py wird diese Datei importieren) ---

if __name__ == "__main__":
    # Dieser Code wird nur ausgeführt, wenn better_aim_tool.py direkt gestartet wird.
    print("Diese Datei ist als Modul gedacht und sollte von main.py importiert werden.")
    print("Zum Testen bitte main.py ausführen.")