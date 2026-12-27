"""Serveur local de la page : la sert, et exécute ce que demandent ses boutons (actualisation, réglages,
désinstallation, mise à jour du programme)."""
import json
import os
import socket
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

from . import config, data, i18n, install, updater
from .i18n import t
from .pipeline import refresh
from .winutil import browse_folder

FIRST_PORT = 8765    # port préféré ; si une autre application l'occupe, on prend le suivant (voir create_server)
PORT_TRIES = 20
PORT = FIRST_PORT    # port réellement utilisé : posé par create_server()
URL = f"http://127.0.0.1:{PORT}/"
# Arrêt du programme après une désinstallation (posé par le mode icône près de l'horloge)
on_quit = None


def wait_page():
    """Page d'attente, le temps de la toute première génération de la page."""
    return ("<!doctype html><meta charset='utf-8'><meta http-equiv='refresh' content='2'><title>LMU Chrono</title>"
            "<body style='background:#0c0d11;color:#b4b8c5;font:16px system-ui;display:grid;place-items:center;"
            f"height:90vh'>{t('wait_page')}</body>").encode("utf-8")


def settings_json():
    """Réglages pour la fenêtre de la roue crantée : valeur choisie (vide = automatique) et valeur détectée."""
    return {
        "player_name": config.SETTINGS.get("player_name", ""),
        "player_detected": data.detect_player_name() or "",
        "game_dir": config.SETTINGS.get("game_dir", ""),
        "game_detected": config.DETECTED_GAME_DIR or "",
        "can_uninstall": config.FROZEN,
    }


def save_settings(body):
    """Enregistre le nom et le dossier du jeu, puis relit tous les résultats (le joueur ou les fichiers changent)."""
    player = (body.get("player_name") or "").strip()
    game_dir = os.path.normpath(body["game_dir"].strip()) if (body.get("game_dir") or "").strip() else ""
    if game_dir and not config.is_game_dir(game_dir):
        raise ValueError(t("bad_game_dir"))
    config.save_settings(player_name=player, game_dir=game_dir)
    data.detect_player_name.cache_clear()
    refresh(sync_xml=True, rebuild=True)
    return t("settings_saved", player=data.player_name() or t("no_driver"))


def save_language(body):
    """Enregistre la langue choisie (drapeaux de la roue crantée) et régénère la page dans cette langue : la page se
    traduit tout de suite côté navigateur, mais le fichier sur disque (rechargement, mode fichier) doit suivre."""
    language = body.get("language")
    if language not in i18n.LANGUAGES:
        raise ValueError(f"language: {language!r}")
    config.save_settings(language=language)
    refresh(sync_xml=False)


class DashboardHandler(BaseHTTPRequestHandler):
    """GET / : la page générée ; GET /api/settings : réglages ; POST /api/… : actions des boutons de la page."""

    def do_GET(self):
        if self.path == "/api/ping":
            # Permet à un deuxième lancement de reconnaître ce programme (et non une autre application) sur le port
            self._send_json({"app": config.APP_NAME})
        elif self.path == "/api/settings":
            self._send_json(settings_json())
        elif self.path in ("/", "/index.html"):
            if not os.path.exists(config.WEB_OUTPUT):
                self._send(200, "text/html; charset=utf-8", wait_page())
                return
            with open(config.WEB_OUTPUT, "rb") as f:
                self._send(200, "text/html; charset=utf-8", f.read())
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        try:
            if self.path == "/api/refresh-xml":
                result = {"message": refresh(sync_xml=True)}
            elif self.path == "/api/settings":
                result = {"message": save_settings(body)}
            elif self.path == "/api/language":
                save_language(body)
                result = {}
            elif self.path == "/api/browse-game-dir":
                result = {"path": browse_folder(t("browse_title"), body.get("initial") or config.GAME_DIR)}
            elif self.path == "/api/uninstall":
                install.uninstall()
                result = {"message": t("uninstalled", app=config.APP_NAME)}
                if on_quit:
                    threading.Timer(1, on_quit).start()   # après l'envoi de la réponse
            elif self.path == "/api/update-app":
                updater.apply_update()
                result = {}
                if on_quit:
                    threading.Timer(1, on_quit).start()   # l'installateur démarre quelques secondes plus tard
            else:
                self.send_error(404)
                return
            self._send_json({"ok": True, **result})
        except Exception as e:
            self._send_json({"ok": False, "message": str(e)})

    def _send_json(self, obj):
        self._send(200, "application/json; charset=utf-8", json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass  # pas de log pour chaque requête


class ExclusiveHTTPServer(HTTPServer):
    """Port réservé en exclusivité. Par défaut, HTTPServer active SO_REUSEADDR, qui sous Windows laisse un deuxième
    programme ouvrir le même port : un deuxième lancement démarrait alors une deuxième instance au lieu de s'arrêter."""
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):   # Windows
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def is_dashboard(port):
    """Vrai si c'est LMU Chrono qui répond sur ce port (et non une autre application)."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=2) as r:
            return json.loads(r.read().decode("utf-8")).get("app") == config.APP_NAME
    except Exception:
        return False


def create_server():
    """Serveur sur 127.0.0.1 (la page n'est pas accessible depuis le réseau), au premier port libre à partir de
    FIRST_PORT. Un port occupé par une autre application est sauté ; occupé par LMU Chrono lui-même (lancé une
    deuxième fois), on renvoie None : PORT et URL désignent alors le tableau de bord déjà lancé."""
    global PORT, URL
    for port in range(FIRST_PORT, FIRST_PORT + PORT_TRIES):
        try:
            httpd = ExclusiveHTTPServer(("127.0.0.1", port), DashboardHandler)
        except OSError:
            if is_dashboard(port):
                PORT, URL = port, f"http://127.0.0.1:{port}/"
                return None
            continue
        PORT, URL = port, f"http://127.0.0.1:{port}/"
        return httpd
    raise OSError(f"Aucun port libre entre {FIRST_PORT} et {FIRST_PORT + PORT_TRIES - 1}")


def serve(open_browser):
    """Mode console (python lmu.py --serve) : sert la page jusqu'à Ctrl+C ou la fermeture de la fenêtre."""
    server = create_server()
    if server is None:
        print(f"ℹ️ Le tableau de bord est déjà lancé : {URL}")
        webbrowser.open(URL)
        return
    print(f"🌐 Tableau de bord : {URL}")
    print("   Laissez cette fenêtre ouverte pendant l'utilisation ; la fermer arrête le tableau de bord.")
    if open_browser:
        webbrowser.open(URL)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
