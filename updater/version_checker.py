"""
Vérificateur de versions de pilotes.
Compare les versions installées avec les dernières versions connues
en interrogeant les API constructeur quand disponibles.
"""

from __future__ import annotations

import platform
import re
import subprocess
from dataclasses import dataclass

import requests
from packaging.version import Version, InvalidVersion

from scanner.hardware import HardwareDevice


@dataclass
class VersionCheckResult:
    """Résultat de la vérification de version pour un périphérique."""
    device: HardwareDevice
    installed_version: str
    latest_version: str
    is_up_to_date: bool | None  # None = impossible à déterminer
    update_source: str = ""     # D'où vient l'info de la dernière version


def _safe_version(v: str) -> Version | None:
    """Parse une version de manière sûre, retourne None si invalide."""
    if not v:
        return None
    # Nettoyer les préfixes courants
    cleaned = re.sub(r'^[vV]', '', v.strip())
    # Prendre uniquement la partie numérique
    m = re.match(r'[\d]+(?:\.[\d]+)*', cleaned)
    if not m:
        return None
    try:
        return Version(m.group(0))
    except InvalidVersion:
        return None


def _compare_versions(installed: str, latest: str) -> bool | None:
    """Compare deux versions. Retourne True si à jour, False sinon, None si impossible."""
    v_inst = _safe_version(installed)
    v_latest = _safe_version(latest)
    if v_inst is None or v_latest is None:
        return None
    return v_inst >= v_latest


# ═══════════════════════════════════════════════════════════════════════════
#  Récupération de la dernière version NVIDIA via leur API
# ═══════════════════════════════════════════════════════════════════════════

def _check_nvidia_latest() -> str:
    """Interroge l'API NVIDIA pour obtenir la dernière version du driver GeForce."""
    try:
        # API publique NVIDIA pour les drivers GeForce (Windows 64-bit, Desktop)
        url = (
            "https://gfwsl.geforce.com/services_toolkit/services/com/"
            "nvidia/services/AjaxDriverService.php"
            "?func=DriverManualLookup"
            "&psid=101"      # GeForce
            "&pfid=816"      # GeForce GTX/RTX (desktop)
            "&osID=57"       # Windows 10/11 64-bit
            "&languageCode=1033"
            "&isWHQL=1"
            "&dch=1"
            "&sort1=0"
            "&numberOfResults=1"
        )
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            ids = data.get("IDS", [])
            if ids:
                return ids[0].get("downloadInfo", {}).get("Version", "")
    except (requests.RequestException, ValueError, KeyError):
        pass
    return ""


# ═══════════════════════════════════════════════════════════════════════════
#  Récupération de versions via le système (Linux)
# ═══════════════════════════════════════════════════════════════════════════

def _check_linux_package_version(package_patterns: list[str]) -> str:
    """Cherche la version d'un paquet installé sous Linux."""
    for pattern in package_patterns:
        try:
            # dpkg (Debian/Ubuntu)
            result = subprocess.run(
                ["dpkg", "-l", pattern],
                capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.splitlines():
                if line.startswith("ii"):
                    parts = line.split()
                    if len(parts) >= 3:
                        return parts[2]
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        try:
            # rpm (Fedora/RHEL)
            result = subprocess.run(
                ["rpm", "-q", pattern, "--queryformat", "%{VERSION}"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    return ""


def _check_nvidia_installed_linux() -> str:
    """Détecte la version du driver NVIDIA installé sous Linux."""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().split("\n")[0]
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fallback: modinfo
    try:
        result = subprocess.run(
            ["modinfo", "nvidia"],
            capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.splitlines():
            if line.startswith("version:"):
                return line.split(":", 1)[1].strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    return ""


# ═══════════════════════════════════════════════════════════════════════════
#  Vérification par périphérique
# ═══════════════════════════════════════════════════════════════════════════

def check_device_version(device: HardwareDevice) -> VersionCheckResult:
    """Vérifie la version du pilote pour un périphérique donné."""
    installed = device.driver_version
    latest = ""
    source = ""

    # GPU NVIDIA : on peut interroger l'API
    if device.vendor == "NVIDIA" and device.category == "gpu":
        if not installed and platform.system() == "Linux":
            installed = _check_nvidia_installed_linux()
            device.driver_version = installed
        latest = _check_nvidia_latest()
        source = "API NVIDIA"

    is_up_to_date = _compare_versions(installed, latest)

    return VersionCheckResult(
        device=device,
        installed_version=installed or "Non détecté",
        latest_version=latest or "Vérification manuelle requise",
        is_up_to_date=is_up_to_date,
        update_source=source,
    )


def check_all_versions(devices: list[HardwareDevice]) -> list[VersionCheckResult]:
    """Vérifie les versions de tous les périphériques."""
    return [check_device_version(dev) for dev in devices]
