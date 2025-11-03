# --- VERSION 2: MIT JA/NEIN DIALOG ---
"""
Enthält alle benutzerdefinierten "Glas"-Design-Widgets für
das Starkins Hub Projekt V2.

- GlassButton: Ein klickbarer Button mit Glas-Effekt.
- GlassPageWidget: Ein Basis-Widget für "Seiten" im QStackedWidget.
- GlassDialog: Ein benutzerdefiniertes Pop-up-Fenster.
- GlassMessageBox: Eine Helfer-Klasse, um schnell Pop-ups anzuzeigen.
"""

import config
from PyQt6.QtWidgets import (
    QPushButton, QWidget, QDialog,
    QVBoxLayout, QLabel, QHBoxLayout,
    QSizePolicy
)
from PyQt6.QtCore import Qt


# --- 1. Der Glas-Button ---

class GlassButton(QPushButton):
    """
    Ein benutzerdefinierter QPushButton mit unserem lila Glas-Design.
    """

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(35)  # Sorgt für eine gute Klickhöhe
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.GLASS_BACKGROUND_COLOR};
                border: 1px solid {config.GLASS_BORDER_COLOR};
                color: white;
                padding: 8px 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {config.GLASS_BUTTON_HOVER_COLOR};
                border: 1px solid {config.GLASS_BORDER_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {config.GLASS_BACKGROUND_COLOR};
                border-style: inset;
                border: 2px solid {config.GLASS_BORDER_COLOR};
            }}
        """)


# --- 2. Das Glas-Seiten-Widget ---

class GlassPageWidget(QWidget):
    """
    Ein Basis-Widget für eine "Seite" im QStackedWidget.
    Es hat den Standard-Glas-Hintergrund.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        # Dies ist notwendig, damit QWidget ein Stylesheet-Hintergrundbild annimmt
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(f"""
            /* * Gilt nur für diese Widget-Klasse, nicht für alle QWidgets.
             * Wichtig: Der Selektor 'GlassPageWidget' muss mit dem Klassennamen überein stimmen.
             */
            GlassPageWidget {{
                background-color: {config.GLASS_BACKGROUND_COLOR};
                border: 1px solid {config.GLASS_BORDER_COLOR};
                border-radius: 8px;
            }}

            /* * Wir können hier auch Standard-Stile für Labels etc. 
             * innerhalb dieser Seite definieren.
             */
            QLabel {{
                color: white;
                font-size: 14px;
                background-color: transparent; /* Wichtig, sonst haben sie weißen Hintergrund */
            }}

            QLineEdit {{
                border: 1px solid {config.GLASS_BORDER_COLOR};
                background-color: rgba(0, 0, 0, 0.3);
                border-radius: 5px;
                padding: 5px;
                color: white;
                font-size: 14px;
            }}
        """)


# --- 3. Das Glas-Pop-up-Dialogfeld (ERWEITERT) ---

class GlassDialog(QDialog):
    """
    Ein benutzerdefiniertes, rahmenloses Dialogfeld im Glas-Design.
    Unterstützt 'ok' (Standard) oder 'yesno' (Ja/Nein) Button-Modi.
    """

    def __init__(self, title, message, parent=None, mode='ok'):
        """
        Initialisiert den Dialog.
        :param title: Titel des Dialogs
        :param message: Angezeigte Nachricht
        :param parent: Eltern-Widget
        :param mode: 'ok' (Standard) oder 'yesno' für Ja/Nein-Buttons
        """
        super().__init__(parent)

        self.setWindowTitle(title)
        self.setModal(True)

        # Entfernt den Standard-Fensterrahmen (Title-Bar, Min/Max-Buttons)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)

        # Wichtig für den Hintergrund
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        # Globaler Stil für das Dialogfeld
        self.setStyleSheet(f"""
            GlassDialog {{
                background-color: {config.GLASS_BACKGROUND_COLOR};
                border: 2px solid {config.GLASS_BORDER_COLOR};
                border-radius: 10px;
                color: white;
                min-width: 350px; /* Mindestbreite für Pop-ups */
            }}
        """)

        # --- Layout ---
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Titel-Label
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: white; padding-bottom: 5px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # Nachrichten-Label
        message_label = QLabel(message)
        message_label.setStyleSheet("font-size: 14px; color: #dddddd;")
        message_label.setWordWrap(True)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(message_label)

        # Spacer
        main_layout.addStretch()

        # --- Button-Layout ---
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        if mode == 'yesno':
            # Ja/Nein-Buttons
            no_button = GlassButton("Nein")
            no_button.clicked.connect(self.reject)  # 'reject' schließt Dialog, gibt False
            no_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

            yes_button = GlassButton("Ja")
            yes_button.clicked.connect(self.accept)  # 'accept' schließt Dialog, gibt True
            yes_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

            button_layout.addWidget(no_button)
            button_layout.addWidget(yes_button)

        else:  # Standard 'ok'-Modus
            # OK-Button
            button_layout.addStretch()  # Schiebt den OK-Button nach rechts
            ok_button = GlassButton("OK")
            ok_button.clicked.connect(self.accept)  # 'accept' schließt den Dialog
            ok_button.setMinimumWidth(120)
            button_layout.addWidget(ok_button)
            button_layout.addStretch()

        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)


class GlassMessageBox:
    """
    Eine einfache Helfer-Klasse, um schnell
    modale Glas-Dialoge anzuzeigen.

    Verwendung:
    GlassMessageBox.show("Titel", "Meine Nachricht", self)
    GlassMessageBox.show_question("Frage", "Sicher?", self)
    """

    @staticmethod
    def show(title, message, parent=None):
        """
        Zeigt einen modalen, gestylten Glas-Dialog (Typ 'ok') an.
        """
        dialog = GlassDialog(title, message, parent, mode='ok')
        dialog.exec()

    # --- NEUE METHODE ---
    @staticmethod
    def show_question(title, message, parent=None):
        """
        Zeigt einen modalen, gestylten Glas-Dialog (Typ 'yesno') an.

        :return: True, wenn "Ja" geklickt wurde, sonst False.
        """
        dialog = GlassDialog(title, message, parent, mode='yesno')
        # .exec() gibt True zurück, wenn accept() aufgerufen wurde (Ja-Button),
        # und False, wenn reject() aufgerufen wurde (Nein-Button).
        return dialog.exec() == QDialog.DialogCode.Accepted


# --- Beispiel-Code (zum Testen dieser Datei) ---
if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget

    # Dieser Code wird nur ausgeführt, wenn custom_widgets.py direkt gestartet wird.

    app = QApplication(sys.argv)

    main_window = QMainWindow()
    main_window.setWindowTitle("Custom Widget Test")
    main_window.setGeometry(100, 100, 400, 500)

    main_window.setStyleSheet("QMainWindow { background-color: #1a0033; }")

    central_widget = QWidget()
    main_window.setCentralWidget(central_widget)

    layout = QVBoxLayout(central_widget)
    layout.setContentsMargins(20, 20, 20, 20)

    # Test 1: OK-Button
    test_button_ok = GlassButton("Test 'OK' Pop-up")
    layout.addWidget(test_button_ok)


    def show_popup_ok():
        print("Zeige OK Pop-up...")
        GlassMessageBox.show(
            "Test-Nachricht",
            "Dies ist eine 'OK'-Nachricht.",
            main_window
        )


    test_button_ok.clicked.connect(show_popup_ok)

    # Test 2: Ja/Nein-Button
    test_button_yesno = GlassButton("Test 'Ja/Nein' Pop-up")
    layout.addWidget(test_button_yesno)


    def show_popup_yesno():
        print("Zeige Ja/Nein Pop-up...")
        result = GlassMessageBox.show_question(
            "Test-Frage",
            "Möchtest du 'Ja' klicken?\n(Testet den Rückgabewert)",
            main_window
        )
        print(f"Ergebnis der Frage: {result}")  # Sollte True (Ja) oder False (Nein) ausgeben


    test_button_yesno.clicked.connect(show_popup_yesno)

    main_window.show()
    sys.exit(app.exec())

