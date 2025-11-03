# --- VERSION 6: BLACKLIST-LOGIK ---
"""
Enthält den QThread-Worker (DiscordBotThread), der den
asynchronen discord.py-Bot in einem separaten Thread ausführt.
"""

import config
import asyncio
# HIER IST DIE KORREKTUR: pyqtSlot hinzugefügt
from PyQt6.QtCore import QThread, pyqtSignal, pyqtSlot

# Versuchen, discord.py zu importieren
try:
    import discord
except ImportError:
    print("=" * 50)
    print("Fehler: 'discord.py' Bibliothek nicht gefunden.")
    print("Bitte installieren Sie sie mit: pip install discord.py")
    print("Der Discord-Worker wird nicht funktionieren.")
    print("=" * 50)
    discord = None


# -----------------------------------------------------------------------------
# 1. Die discord.py Client-Klasse
# -----------------------------------------------------------------------------
class MyClient(discord.Client):
    """
    Unsere angepasste discord.Client-Klasse.
    Wir überschreiben hier die 'on_...' Event-Methoden.
    """

    def __init__(self, *args, **kwargs):
        # 'main_thread' ist unsere QThread-Instanz,
        # damit wir Signale an sie senden können
        self.main_thread = kwargs.pop('main_thread', None)
        super().__init__(*args, **kwargs)

        self.guild = None

    async def on_ready(self):
        """Wird aufgerufen, wenn der Bot erfolgreich verbunden ist."""
        print(f'[Discord] Bot ist eingeloggt als: {self.user.name}')

        try:
            self.guild = self.get_guild(config.DISCORD_SERVER_ID)
            if not self.guild:
                print(f"[Discord] FEHLER: Server-ID {config.DISCORD_SERVER_ID} nicht gefunden.")
                self.main_thread.bot_failed.emit(f"Server (ID {config.DISCORD_SERVER_ID}) nicht gefunden.")
                return

            # Sende 'ready'-Signal an die UI
            self.main_thread.bot_ready.emit(self.user.name)

            # Sende initiale Daten
            await self.update_member_count()
            await self.update_voice_channels()

        except Exception as e:
            print(f"[Discord] Fehler in on_ready: {e}")
            self.main_thread.bot_failed.emit(str(e))

    async def update_member_count(self):
        """Sendet die aktuelle Mitgliederzahl."""
        if self.guild:
            # Stellt sicher, dass der Mitglieder-Cache aktuell ist
            if not self.guild.chunked:
                await self.guild.chunk()
            count = self.guild.member_count
            self.main_thread.member_count_updated.emit(count)
            # print(f"[Discord] Mitgliederzahl gesendet: {count}")

    async def update_voice_channels(self):
        """Sendet eine Übersicht der Voice-Kanäle und deren Mitglieder."""
        if not self.guild:
            return

        # Stellt sicher, dass die Konfigurationsvariable existiert
        if not hasattr(config, 'VOICE_CHANNEL_ID_BLACKLIST'):
            print("[Discord] FEHLER: 'VOICE_CHANNEL_ID_BLACKLIST' nicht in config.py gefunden.")
            # Fallback: leere Liste verwenden
            config.VOICE_CHANNEL_ID_BLACKLIST = []

        voice_data = {}
        for channel in self.guild.voice_channels:

            # --- HIER IST DIE NEUE LOGIK ---
            # Prüft, ob der Kanal NICHT in der Blacklist ist.
            if channel.id not in config.VOICE_CHANNEL_ID_BLACKLIST:
                member_names = [member.display_name for member in channel.members]
                voice_data[channel.name] = member_names

        self.main_thread.voice_channels_updated.emit(voice_data)
        # print(f"[Discord] Voice-Daten (Blacklist-Modus) gesendet: {voice_data}")

    async def on_voice_state_update(self, member, before, after):
        """Wird aufgerufen, wenn jemand den Voice-Status ändert."""

        # --- VEREINFACHTE LOGIK ---
        # Wenn die Änderung auf unserem Server stattfindet,
        # sende einfach ein volles Update. Die Blacklist
        # in update_voice_channels kümmert sich um den Rest.

        if member.guild == self.guild:
            print("[Discord] Voice-Status-Änderung (beliebiger Kanal) erkannt, sende Update...")
            await self.update_voice_channels()

    async def on_member_join(self, member):
        """Wird aufgerufen, wenn ein Mitglied beitritt."""
        if member.guild == self.guild:
            print("[Discord] Mitglied beigetreten, sende Update...")
            await self.update_member_count()

    async def on_member_remove(self, member):
        """Wird aufgerufen, wenn ein Mitglied geht."""
        if member.guild == self.guild:
            print("[Discord] Mitglied gegangen, sende Update...")
            await self.update_member_count()

    async def on_message(self, message):
        """Wird aufgerufen, wenn eine Nachricht gesendet wird."""
        if message.channel.id == config.NEWS_CHANNEL_ID:
            print("[Discord] News-Nachricht empfangen, sende an UI...")
            # Ignoriere Nachrichten vom Bot selbst
            if message.author == self.user:
                return

            self.main_thread.news_message_received.emit(
                message.author.display_name,
                message.content
            )


# -----------------------------------------------------------------------------
# 2. Die QThread-Wrapper-Klasse
# -----------------------------------------------------------------------------
class DiscordBotThread(QThread):
    """
    Dieser QThread startet und verwaltet den asyncio-Bot.
    Er dient als Brücke zwischen discord.py (asyncio) und PyQt (Signale).
    """

    # Signale, die an die UI (DiscordPage) gesendet werden
    bot_ready = pyqtSignal(str)
    bot_failed = pyqtSignal(str)  # NEU
    member_count_updated = pyqtSignal(int)
    voice_channels_updated = pyqtSignal(dict)
    news_message_received = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        print("[Discord Worker] Thread initialisiert.")

        if not discord:
            self.bot_failed.emit("discord.py nicht installiert")
            return

        self.token = config.DISCORD_BOT_TOKEN
        if self.token == "DEIN_DISCORD_BOT_TOKEN_HIER":
            print("[Discord] FEHLER: Bot-Token in config.py nicht gesetzt.")
            # Wir können hier noch kein Signal senden, da der Thread noch nicht läuft
            # aber wir setzen ein Flag, damit run() fehlschlägt.
            self.token = None

            # --- NEUE STABILE LOOP-ERSTELLUNG ---
        # 1. Erstelle die asyncio-Loop im Hauptthread (Konstruktor)
        try:
            self.loop = asyncio.get_event_loop_policy().new_event_loop()
        except Exception as e:
            print(f"[Discord Worker] Konnte asyncio-Loop nicht erstellen: {e}")
            self.loop = None
            return

        # 2. Erstelle die Intents und den Client
        self.intents = discord.Intents.default()
        self.intents.members = True  # Erfordert Privilegierte Intents im Dev-Portal
        self.intents.voice_states = True
        self.intents.message_content = True  # Falls benötigt

        self.client = MyClient(intents=self.intents, main_thread=self)

    def run(self):
        """Die Hauptmethode des QThread. Startet die asyncio-Loop."""
        if not self.loop or not self.client or not self.token:
            if not self.token:
                self.bot_failed.emit("Bot-Token nicht gesetzt")
            print("[Discord Worker] Thread kann nicht starten (Loop/Client/Token fehlt).")
            return

        print("[Discord Worker] Thread gestartet, starte asyncio-Loop...")

        # 3. Setze die Loop als die "aktuelle" Loop FÜR DIESEN THREAD
        asyncio.set_event_loop(self.loop)

        try:
            print("[Discord Worker] Versuche Bot-Login...")
            # 4. Starte den Bot. Dies blockiert den Thread (was gewollt ist)
            # bis der Bot durch .close() wird.
            self.loop.run_until_complete(self.client.start(self.token))

        except discord.errors.LoginFailure:
            print("[Discord Worker] FEHLER: Bot-Login fehlgeschlagen. Falscher Token?")
            self.bot_failed.emit("Login fehlgeschlagen (Falscher Token?)")
        except Exception as e:
            print(f"[Discord Worker] Allgemeiner Fehler beim Bot-Start: {e}")
            self.bot_failed.emit(str(e))
        finally:
            print("[Discord Worker] Asyncio-Loop beendet.")
            self.loop.close()

    @pyqtSlot()
    def logout_bot(self):
        """Slot, der von main.py aufgerufen wird, um den Bot zu stoppen."""
        if self.client and self.loop and self.client.is_ready():
            print("[Discord Worker] Stoppe Bot...")
            # 5. Sende das .close() Coroutine sicher an die asyncio-Loop
            asyncio.run_coroutine_threadsafe(self.client.close(), self.loop)

        elif self.loop and self.loop.is_running():
            # Fallback, falls der Bot nie 'ready' wurde, aber die Loop läuft
            self.loop.call_soon_threadsafe(self.loop.stop)

