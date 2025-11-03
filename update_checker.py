# --- VERSION 3: FINAL SYNC (mit pyqtSlot) ---
"""
Enthält den QObject-Worker (UpdateWorker), der auf GitHub
nach neuen App-Versionen sucht.
"""

import config
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot  # pyqtSlot importiert

# Versuchen, 'requests' zu importieren
try:
    import requests
    from packaging import version as pkg_version  # Zum Vergleichen von Versionen
except ImportError:
    print("=" * 50)
    print("Fehler: 'requests' oder 'packaging' Bibliothek nicht gefunden.")
    print("Bitte installieren Sie sie mit: pip install requests packaging")
    print("Der Update-Checker wird nicht funktionieren.")
    print("=" * 50)
    requests = None
    pkg_version = None


class UpdateWorker(QObject):
    """
    Dieser Worker läuft in einem separaten Thread, prüft die GitHub-Releases
    und sendet Signale an das Hauptfenster (MainWindow).
    """

    # Signal: (gefundene Version, Release-Notizen)
    update_available = pyqtSignal(str, str)
    # Signal: (Fehlermeldung)
    error_occurred = pyqtSignal(str)
    # Signal: (Wird gesendet, wenn keine neue Version da ist)
    no_update_available = pyqtSignal()
    # Signal: (Wird immer gesendet, wenn der Worker fertig ist)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.current_version = config.APP_VERSION

        # API-URL für GitHub-Releases
        # (Wir müssen 'https:' durch 'https://' ersetzen, falls es fehlt)
        base_url = config.GITHUB_REPO_URL
        if base_url.startswith("https/"):
            base_url = base_url.replace("https/", "https://")

        if "github.com" not in base_url:
            self.api_url = None
            print(f"[Update] FEHLER: GITHUB_REPO_URL in config.py ist ungültig: {base_url}")
            return

        try:
            # Extrahiert "BENUTZER/REPO" aus "https://github.com/BENUTZER/REPO"
            user_repo = "/".join(base_url.split("/")[-2:])
            self.api_url = f"https://api.github.com/repos/{user_repo}/releases/latest"
        except Exception as e:
            print(f"[Update] FEHLER beim Erstellen der API-URL: {e}")
            self.api_url = None

    @pyqtSlot()
    def check_for_updates(self):
        """
        Dies ist die Hauptmethode, die vom QThread aufgerufen wird.
        Sie führt den Check durch und sendet dann 'finished'.
        """
        if not requests or not self.api_url or not pkg_version:
            print("[Update] 'requests' oder 'packaging' nicht installiert oder URL ungültig. Breche ab.")
            if requests:  # Nur 'packaging' fehlt
                self.error_occurred.emit("Fehler: 'packaging' lib fehlt.")
            self.finished.emit()
            return

        print(f"[Update] Prüfe auf Updates unter: {self.api_url}")

        try:
            # GitHub API-Anfrage
            response = requests.get(self.api_url, timeout=5)  # 5 Sek Timeout
            response.raise_for_status()  # Löst Fehler aus bei 4xx/5xx

            data = response.json()

            latest_version_tag = data.get("tag_name", "0.0.0")
            # Entfernt oft ein 'v' am Anfang, z.B. "v1.2.0" -> "1.2.0"
            if latest_version_tag.startswith('v'):
                latest_version_tag = latest_version_tag[1:]

            release_notes = data.get("body", "Keine Beschreibung verfügbar.")

            print(f"[Update] Aktuelle Version: {self.current_version}, Gefundene Version: {latest_version_tag}")

            # Versionen vergleichen
            if (pkg_version.parse(latest_version_tag) >
                    pkg_version.parse(self.current_version)):

                # NEUE VERSION GEFUNDEN
                print("[Update] Neue Version gefunden!")
                self.update_available.emit(latest_version_tag, release_notes)

            else:
                # App ist aktuell
                print("[Update] App ist auf dem neuesten Stand.")
                self.no_update_available.emit()

        except requests.exceptions.RequestException as e:
            print(f"[Update] Prüfung fehlgeschlagen (Netzwerk/API): {e}")
            self.error_occurred.emit(f"Prüfung fehlgeschlagen: {e}")
        except Exception as e:
            print(f"[Update] Prüfung fehlgeschlagen (Allgemein): {e}")
            self.error_occurred.emit(f"Fehler bei der Prüfung: {e}")

        finally:
            # WICHTIG: Signal senden, dass der Thread fertig ist
            self.finished.emit()

