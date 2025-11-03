# config.py
"""
Enthält alle globalen Konfigurationen und statischen Variablen
für das Starkins Hub Projekt.
"""

# --- App Konfiguration ---
APP_VERSION = "2.0.0"
APP_NAME = "Starkins Hub V2"
GITHUB_REPO_URL = "https/github.com/Lechon88/StarkinsHubApp" # Wichtig für Update-Checker

# --- Discord Bot Konfiguration ---
# ! WICHTIG: Setze deinen echten Bot-Token hier ein
DISCORD_BOT_TOKEN = "MTI3MTg3MjIzODAyNjQ5NDAzNA.GxWN4r.a2Iv4mo0OErlWjIN796iZm0yfdfIwLkJerzSNE"

# IDs der Kanäle/Server, die der Bot überwachen soll
# (Beispiel-IDs, ersetzen!)
DISCORD_SERVER_ID = 1387361911171055657
NEWS_CHANNEL_ID = 1401947428772515930
VOICE_CHANNEL_ID_BLACKLIST = [1433515471830782102, 1417175098955137104, 1426635289551442082, 1401945137222783166, 1401946383056896062]
MEMBER_COUNT_CHANNEL_ID = 123456789012345682 # Kanal, dessen Name die Mitgliederzahl anzeigt?

# --- Minecraft Server Konfiguration ---
MINECRAFT_SERVER_IP = "82.82.254.95"
MINECRAFT_SERVER_PORT = 25565 # Standard-Port

# --- BetterAim Tool Konfiguration ---
# Standard-Tastenbelegungen (können in der UI geändert werden)
DEFAULT_AIM_KEY = 'caps_lock'
DEFAULT_TRIGGER_KEY = 'alt_l'

# Mausempfindlichkeit und Fadenkreuz-Farbe (Beispiel)
DEFAULT_MOUSE_SENSITIVITY = 1.2
CROSSHAIR_COLOR = (255, 0, 255, 200) # RGBA für das lila Fadenkreuz

# HTTP-Server für BetterAim (falls benötigt)
HTTP_SERVER_PORT = 8080

# --- Style-Konfiguration ---
# Wir können sogar Teile des Stylesheets hier zentralisieren
GLASS_BACKGROUND_COLOR = "rgba(45, 10, 80, 0.75)" # Ein tiefes Lila mit Transparenz
GLASS_BORDER_COLOR = "rgba(140, 70, 255, 0.8)"
GLASS_BUTTON_HOVER_COLOR = "rgba(70, 30, 120, 0.9)"