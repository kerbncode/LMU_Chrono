"""Mise à jour en un clic (bouton du bandeau « nouvelle version ») : télécharge l'installateur de la dernière release
GitHub, vérifie son empreinte SHA-256, puis le lance après l'arrêt du programme. Réservé à la version installée par
l'installateur ; la version portable renvoie vers la page de la release.

Le serveur interroge lui-même GitHub (il ne fait pas confiance à une adresse donnée par la page) et ne télécharge
que le fichier `LMU-Chrono-Setup.exe` de la release du dépôt, dont l'empreinte annoncée par l'API de GitHub doit
correspondre au fichier reçu."""
import hashlib
import json
import os
import shutil
import tempfile
import urllib.request

from . import config, install
from .i18n import t

ASSET_NAME = "LMU-Chrono-Setup.exe"
HEADERS = {"User-Agent": "LMU-Chrono", "Accept": "application/vnd.github+json"}


def _version_parts(version):
    return [int(n) if n.isdigit() else 0 for n in str(version).lstrip("vV").split(".")]


def is_newer(latest, current):
    a, b = _version_parts(latest), _version_parts(current)
    size = max(len(a), len(b))
    return a + [0] * (size - len(a)) > b + [0] * (size - len(b))


def _get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def _download(url, expected_sha256, destination):
    """Télécharge url vers destination ; supprime le fichier et lève une erreur si l'empreinte ne correspond pas."""
    digest = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as response, \
            open(destination, "wb") as out:
        while chunk := response.read(1 << 16):
            digest.update(chunk)
            out.write(chunk)
    if digest.hexdigest().lower() != expected_sha256.lower():
        os.remove(destination)
        raise RuntimeError(t("update_bad_hash"))


def apply_update():
    """Télécharge et programme l'installation de la dernière version. L'appelant arrête ensuite le programme : le
    lancement de l'installateur, quelques secondes plus tard, remplace l'exécutable et le relance."""
    if not install.windows_uninstaller():
        raise RuntimeError(t("update_not_installed"))
    try:
        release = _get_json(f"https://api.github.com/repos/{config.GITHUB_REPO}/releases/latest")
    except Exception as e:
        raise RuntimeError(t("update_download_failed", error=e))
    if not is_newer(release.get("tag_name", ""), config.VERSION):
        raise RuntimeError(t("update_none"))
    asset = next((a for a in release.get("assets", []) if a.get("name") == ASSET_NAME), None)
    url = (asset or {}).get("browser_download_url", "")
    if not url.startswith(f"https://github.com/{config.GITHUB_REPO}/releases/download/"):
        raise RuntimeError(t("update_no_asset"))
    digest = asset.get("digest") or ""
    if not digest.startswith("sha256:"):
        raise RuntimeError(t("update_no_digest"))

    folder = os.path.join(tempfile.gettempdir(), config.APP_NAME + " update")
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    setup = os.path.join(folder, ASSET_NAME)
    try:
        _download(url, digest[len("sha256:"):], setup)
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(t("update_download_failed", error=e))

    code, error = install.run_detached([
        "ping 127.0.0.1 -n 4 > nul",   # environ 3 secondes, le temps que LMU Chrono se ferme
        f'"{setup}" /SILENT',          # l'installateur rouvre LMU Chrono à la fin (voir installer\LMU-Chrono.iss)
        f'rmdir /s /q "{folder}"',
    ])
    if code != 0:
        raise RuntimeError(t("update_download_failed", error=error or code))
