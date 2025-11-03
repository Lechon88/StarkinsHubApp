# --- VERSION 4: MIT SLOT-SIGNATUR-FIX ---
"""
Enthält die UI-Seite (Klasse DiscordPage) für
den Discord-Status-Tab.
"""

import config  # <-- HIER IST DIE KORREKTUR
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QScrollArea, QFrame,
    QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QFont

# Importiert unsere Basis-Widgets
from custom_widgets import GlassPageWidget


class DiscordPage(GlassPageWidget):
    """
    Diese Seite zeigt Live-Informationen vom Discord-Bot an.
    Sie empfängt Signale vom DiscordBotThread (Worker).
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)

        # --- Linke Spalte (Status & Voice) ---
        left_column_layout = QVBoxLayout()
        left_column_layout.setSpacing(15)

        # Sektion: Bot-Status
        self.bot_status_label = self.create_section_label("Bot-Status:")
        left_column_layout.addWidget(self.bot_status_label)

        # Sektion: Mitgliederzahl
        self.member_count_label = self.create_section_label("Mitglieder:")
        left_column_layout.addWidget(self.member_count_label)

        # Sektion: Voice-Kanäle
        voice_title_label = QLabel("Aktive Voice-Kanäle:")
        voice_title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white; margin-top: 10px;")
        left_column_layout.addWidget(voice_title_label)

        # Container für Voice-Kanäle (Liste)
        self.voice_list_widget = QWidget()
        self.voice_list_widget.setObjectName("VoiceListContainer")
        self.voice_list_layout = QVBoxLayout(self.voice_list_widget)
        self.voice_list_layout.setContentsMargins(0, 0, 0, 0)
        self.voice_list_layout.setSpacing(5)
        self.voice_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Scroll-Bereich für Voice-Kanäle
        voice_scroll_area = QScrollArea()
        voice_scroll_area.setWidgetResizable(True)
        voice_scroll_area.setWidget(self.voice_list_widget)
        voice_scroll_area.setStyleSheet("background-color: transparent; border: none;")

        left_column_layout.addWidget(voice_scroll_area)  # Fügt den Scroll-Bereich hinzu

        self.main_layout.addLayout(left_column_layout, 1)  # Linke Spalte, dehnbar

        # --- Rechte Spalte (News-Feed) ---
        right_column_layout = QVBoxLayout()
        right_column_layout.setSpacing(15)

        news_title_label = QLabel("News-Feed:")
        news_title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        right_column_layout.addWidget(news_title_label, 0)  # Nicht dehnbar

        # Container für News-Nachrichten
        self.news_feed_widget = QWidget()
        self.news_feed_widget.setObjectName("NewsFeedContainer")
        self.news_feed_layout = QVBoxLayout(self.news_feed_widget)
        self.news_feed_layout.setContentsMargins(10, 10, 10, 10)
        self.news_feed_layout.setSpacing(8)
        self.news_feed_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Scroll-Bereich für News
        news_scroll_area = QScrollArea()
        news_scroll_area.setWidgetResizable(True)
        news_scroll_area.setWidget(self.news_feed_widget)
        news_scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: rgba(0, 0, 0, 0.2);
                border: 1px solid {config.GLASS_BORDER_COLOR};
                border-radius: 5px;
            }}
            QScrollBar:vertical {{
                border: none;
                background: rgba(0, 0, 0, 0.3);
                width: 10px;
                margin: 0px 0px 0px 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {config.GLASS_BORDER_COLOR};
                min-height: 20px;
                border-radius: 5px;
            }}
        """)

        right_column_layout.addWidget(news_scroll_area, 1)  # Dehnbar

        self.main_layout.addLayout(right_column_layout, 2)  # Rechte Spalte, 2x so breit

        # Initial-Status setzen
        self.update_bot_status_slot("<Verbinde...>", "yellow")
        self.update_member_count_slot(0)
        self.update_voice_list_slot({})
        self.add_news_message("System", "Warte auf neue Nachrichten...")

    def create_section_label(self, text_template):
        """Erstellt ein Standard-Label für die linke Spalte."""
        label = QLabel(text_template.replace(":", ": <Warte...>"))
        label.setStyleSheet("font-size: 16px; color: yellow;")
        label.setWordWrap(True)
        return label

    def add_news_message(self, author, content):
        """Fügt eine neue Nachrichten-Widget zum News-Feed hinzu."""
        message_widget = QFrame()
        message_widget.setFrameShape(QFrame.Shape.StyledPanel)
        message_widget.setObjectName("NewsMessage")
        message_widget.setStyleSheet(f"""
            #NewsMessage {{
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid {config.GLASS_BORDER_COLOR};
                border-radius: 5px;
                padding: 5px;
            }}
        """)

        message_layout = QVBoxLayout(message_widget)

        author_label = QLabel(f"Von: {author}")
        author_label.setStyleSheet("font-weight: bold; color: #a0a0ff;")  # Lila-Blau

        content_label = QLabel(content)
        content_label.setWordWrap(True)
        content_label.setStyleSheet("color: white;")

        message_layout.addWidget(author_label)
        message_layout.addWidget(content_label)

        # Fügt neue Nachrichten oben ein
        self.news_feed_layout.insertWidget(0, message_widget)

        # Begrenzt die Anzahl der Nachrichten (z.B. auf 20)
        if self.news_feed_layout.count() > 20:
            # Das letzte Widget entfernen
            item = self.news_feed_layout.takeAt(self.news_feed_layout.count() - 1)
            if item.widget():
                item.widget().deleteLater()

    # --- SLOTS (Empfänger für Signale von main.py/worker) ---

    # --- KORRIGIERTER SLOT ---
    # Dieser Slot akzeptiert jetzt ZWEI Signaturen:
    # 1. @pyqtSlot(str) -> Wird vom bot_ready[str] Signal getroffen
    # 2. @pyqtSlot(str, str) -> Wird für manuelle Aufrufe (init, error) getroffen
    @pyqtSlot(str)
    @pyqtSlot(str, str)
    def update_bot_status_slot(self, text, color="white"):
        """
        Aktualisiert das Bot-Status-Label.
        Unterscheidet, ob es der 'bot_ready'-Aufruf (1 Arg)
        oder ein manueller Aufruf (2 Args) ist.
        """
        # Wenn color == "white" (Standard), ist dies der 1-Argument-Aufruf
        # vom bot_ready[str] Signal. 'text' enthält den Bot-Namen.
        if color == "white":
            bot_name = text
            self.bot_status_label.setText(f"Bot-Status: Online ({bot_name})")
            self.bot_status_label.setStyleSheet(f"font-size: 16px; color: green; font-weight: bold;")
        else:
            # Dies ist ein 2-Argument-Aufruf (z.B. "Verbinde..." in Gelb
            # oder der Fehler-Slot, der dies weiterleitet).
            self.bot_status_label.setText(f"Bot-Status: {text}")
            self.bot_status_label.setStyleSheet(f"font-size: 16px; color: {color}; font-weight: bold;")

    @pyqtSlot(str)
    def bot_failed_slot(self, error_message):
        """Wird aufgerufen, wenn der Bot-Login fehlschlägt."""
        # Leitet an den 2-Argument-Slot weiter
        self.update_bot_status_slot(f"Fehler! {error_message}", "red")

    @pyqtSlot(int)
    def update_member_count_slot(self, count):
        """Aktualisiert das Mitglieder-Label."""
        self.member_count_label.setText(f"Mitglieder: {count}")
        self.member_count_label.setStyleSheet("font-size: 16px; color: white;")

    @pyqtSlot(dict)
    def update_voice_list_slot(self, voice_data):
        """Aktualisiert die Liste der Voice-Kanäle."""
        # 1. Alle alten Widgets löschen
        while self.voice_list_layout.count():
            item = self.voice_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # 2. Neue Widgets erstellen
        if not voice_data:
            no_one_label = QLabel("Niemand ist in den Voice-Kanälen.")
            no_one_label.setStyleSheet("color: #aaaaaa; font-style: italic;")
            self.voice_list_layout.addWidget(no_one_label)
            return

        for channel_name, members in voice_data.items():
            # Kanal-Name
            channel_label = QLabel(f"🔊 {channel_name}")
            channel_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #a0a0ff;")
            self.voice_list_layout.addWidget(channel_label)

            # Mitglieder in diesem Kanal
            for member_name in members:
                member_label = QLabel(f"    - {member_name}")
                member_label.setStyleSheet("font-size: 14px; color: white;")
                self.voice_list_layout.addWidget(member_label)

    @pyqtSlot(str, str)
    def update_news_feed_slot(self, author, content):
        """Fügt eine neue Nachricht zum News-Feed hinzu."""

        # Prüfen, ob die erste Nachricht "Warte..." ist
        first_item = self.news_feed_layout.itemAt(0)
        if first_item and first_item.widget():
            author_label = first_item.widget().findChild(QLabel, "", Qt.FindChildOption.FindChildrenRecursively)
            # (Dies ist eine wackelige Prüfung, aber OK für den Zweck)
            if author_label and "System" in author_label.text():
                # Altes Widget entfernen
                item = self.news_feed_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

        self.add_news_message(author, content)

