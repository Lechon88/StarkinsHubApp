"""
Enthält die 'Minecraft Status' Seite (UI) für das Starkins Hub Projekt V2.

Diese Seite erbt von GlassPageWidget und definiert die UI-Elemente
(Labels, Listen), um die Daten vom MinecraftWorker anzuzeigen.
"""

import config
from PyQt6.QtWidgets import (
    QVBoxLayout, QLabel, QGridLayout,
    QScrollArea, QWidget, QFrame
)
from PyQt6.QtCore import Qt, pyqtSlot

# Importiert unsere benutzerdefinierten Widgets
from custom_widgets import GlassPageWidget


class MinecraftPage(GlassPageWidget):
    """
    Definiert die UI für die "Minecraft Status"-Seite.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Titel
        title_label = QLabel("Minecraft Server Status")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; padding-bottom: 10px;")
        main_layout.addWidget(title_label)

        # Grid-Layout für die Status-Infos
        grid_layout = QGridLayout()
        grid_layout.setSpacing(10)

        # --- Statische Labels (links) ---
        grid_layout.addWidget(self.create_info_label("Server IP:"), 0, 0)
        grid_layout.addWidget(self.create_info_label("Server Status:"), 1, 0)
        grid_layout.addWidget(self.create_info_label("Spieler:"), 2, 0)
        grid_layout.addWidget(self.create_info_label("Latenz:"), 3, 0)
        grid_layout.addWidget(self.create_info_label("Version:"), 4, 0)

        # --- Dynamische Value-Labels (rechts) ---
        self.ip_label = self.create_value_label(f"{config.MINECRAFT_SERVER_IP}")
        self.status_label = self.create_value_label("Prüfe...")
        self.players_label = self.create_value_label("- / -")
        self.latency_label = self.create_value_label("- ms")
        self.version_label = self.create_value_label("-")

        # Status-Label anfangs auf "Suche..." (gelb)
        self.status_label.setStyleSheet(self.get_status_style("checking"))

        grid_layout.addWidget(self.ip_label, 0, 1)
        grid_layout.addWidget(self.status_label, 1, 1)
        grid_layout.addWidget(self.players_label, 2, 1)
        grid_layout.addWidget(self.latency_label, 3, 1)
        grid_layout.addWidget(self.version_label, 4, 1)

        # Sorgen, dass Spalte 1 (Werte) sich ausdehnt
        grid_layout.setColumnStretch(1, 1)

        main_layout.addLayout(grid_layout)

        # Trennlinie
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background-color: " + config.GLASS_BORDER_COLOR + "; height: 1px;")
        main_layout.addWidget(line)

        # --- Spielerliste Sektion ---
        players_title = self.create_info_label("Spieler Online:")
        main_layout.addWidget(players_title)

        # Scroll-Bereich für die Spielerliste
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("background: transparent; border: none;")

        # Container-Widget für die Spieler-Labels
        self.player_list_widget = QWidget()
        self.player_list_widget.setStyleSheet("background: transparent;")

        # Layout für die Spieler-Labels
        self.player_list_layout = QVBoxLayout(self.player_list_widget)
        self.player_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.player_list_widget)
        main_layout.addWidget(scroll_area)  # Fügt den Scroll-Bereich zum Hauptlayout hinzu

        # Standard-Label, wenn niemand online ist
        self.no_players_label = self.create_value_label("Niemand ist online.")
        self.player_list_layout.addWidget(self.no_players_label)

    # --- Helper-Funktionen für Label-Erstellung ---

    def create_info_label(self, text):
        """Erstellt ein statisches Info-Label (z.B. 'Status:')"""
        label = QLabel(text)
        label.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        return label

    def create_value_label(self, text):
        """Erstellt ein dynamisches Wert-Label (z.B. 'Online')"""
        label = QLabel(text)
        label.setStyleSheet("font-size: 16px; color: #dddddd;")
        return label

    def get_status_style(self, status_key):
        """Gibt den CSS-Stil für den Server-Status zurück (Rot/Grün/Gelb)"""
        styles = {
            "online": "font-size: 16px; font-weight: bold; color: #4CAF50; /* Grün */",
            "offline": "font-size: 16px; font-weight: bold; color: #F44336; /* Rot */",
            "checking": "font-size: 16px; font-weight: bold; color: #FFC107; /* Gelb */"
        }
        return styles.get(status_key, styles["offline"])

    # --- SLOTS (Empfänger für Worker-Signale) ---

    @pyqtSlot(int, int, float, str)
    def update_status_slot(self, players_online, players_max, latency, version):
        """
        Dieser Slot wird mit dem 'status_updated' Signal
        des MinecraftWorkers verbunden.
        """
        self.status_label.setText("Online")
        self.status_label.setStyleSheet(self.get_status_style("online"))

        self.players_label.setText(f"{players_online} / {players_max}")
        self.latency_label.setText(f"{latency:.2f} ms")  # Latenz auf 2 Nachkommastellen
        self.version_label.setText(version)

    @pyqtSlot(list)
    def update_player_list_slot(self, player_names):
        """
        Dieser Slot wird mit dem 'player_list_updated' Signal
        des MinecraftWorkers verbunden.
        """
        # Altes Player-Layout leeren
        for i in reversed(range(self.player_list_layout.count())):
            self.player_list_layout.itemAt(i).widget().setParent(None)

        if not player_names:
            # "Niemand online"-Label wieder hinzufügen
            self.no_players_label = self.create_value_label("Niemand ist online.")
            self.player_list_layout.addWidget(self.no_players_label)
        else:
            # Labels für jeden Spieler hinzufügen
            for name in sorted(player_names):  # Alphabetisch sortiert
                player_label = self.create_value_label(f"- {name}")
                self.player_list_layout.addWidget(player_label)

    @pyqtSlot(str)
    def error_slot(self, error_message):
        """
        Dieser Slot wird mit dem 'error_occurred' Signal
        des MinecraftWorkers verbunden.
        """
        self.status_label.setText(error_message)
        self.status_label.setStyleSheet(self.get_status_style("offline"))

        self.players_label.setText("- / -")
        self.latency_label.setText("- ms")
        self.version_label.setText("-")

        # Spielerliste leeren
        self.update_player_list_slot([])