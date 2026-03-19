"""
Base de données des liens de téléchargement constructeur pour chaque type de pilote.
Fournit des URL directes vers les pages de téléchargement officielles.
"""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class DriverDownloadInfo:
    """Informations de téléchargement pour un pilote."""
    vendor: str
    category: str
    display_name: str
    download_url: str
    support_url: str
    description: str = ""


# ═══════════════════════════════════════════════════════════════════════════
#  Base de liens de téléchargement par constructeur + catégorie
# ═══════════════════════════════════════════════════════════════════════════

_DOWNLOAD_DB: list[DriverDownloadInfo] = [
    # ── GPU NVIDIA ────────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="NVIDIA",
        category="gpu",
        display_name="NVIDIA GeForce / Quadro Drivers",
        download_url="https://www.nvidia.com/Download/index.aspx",
        support_url="https://www.nvidia.com/en-us/drivers/",
        description="Pilotes GeForce Game Ready / Studio / Quadro",
    ),
    # ── GPU AMD ───────────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="AMD",
        category="gpu",
        display_name="AMD Radeon Software Adrenalin",
        download_url="https://www.amd.com/en/support/download/drivers.html",
        support_url="https://www.amd.com/en/support",
        description="Pilotes AMD Radeon / Radeon Pro",
    ),
    # ── GPU Intel ─────────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Intel",
        category="gpu",
        display_name="Intel Arc / UHD Graphics Drivers",
        download_url="https://www.intel.com/content/www/us/en/download/785597/intel-arc-iris-xe-graphics-whql-windows.html",
        support_url="https://www.intel.com/content/www/us/en/support/detect.html",
        description="Pilotes Intel Arc / Iris Xe / UHD Graphics",
    ),
    # ── Réseau Intel ──────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Intel",
        category="network",
        display_name="Intel Network Adapter Drivers",
        download_url="https://www.intel.com/content/www/us/en/download/727998/intel-network-adapter-driver-for-microsoft-windows-11.html",
        support_url="https://www.intel.com/content/www/us/en/support/detect.html",
        description="Pilotes Ethernet / Wi-Fi Intel",
    ),
    # ── Réseau Realtek ────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Realtek",
        category="network",
        display_name="Realtek Network Drivers",
        download_url="https://www.realtek.com/Download/List?cate_id=584",
        support_url="https://www.realtek.com/Download",
        description="Pilotes Ethernet Realtek (RTL8111/8168/8125…)",
    ),
    # ── Réseau Broadcom ───────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Broadcom",
        category="network",
        display_name="Broadcom Network Drivers",
        download_url="https://www.broadcom.com/support/download-search",
        support_url="https://www.broadcom.com/support",
        description="Pilotes réseau / Wi-Fi Broadcom",
    ),
    # ── Réseau Qualcomm Atheros ───────────────────────────────────────
    DriverDownloadInfo(
        vendor="Qualcomm Atheros",
        category="network",
        display_name="Qualcomm Atheros / Killer Network Drivers",
        download_url="https://www.qualcomm.com/products/technology/wi-fi",
        support_url="https://www.killernetworking.com/support/downloads",
        description="Pilotes Wi-Fi Qualcomm Atheros / Killer",
    ),
    # ── Audio Realtek ─────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Realtek",
        category="audio",
        display_name="Realtek High Definition Audio Drivers",
        download_url="https://www.realtek.com/Download/List?cate_id=593",
        support_url="https://www.realtek.com/Download",
        description="Pilotes Realtek HD Audio (ALC8xx / ALC12xx)",
    ),
    # ── Audio Intel ───────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Intel",
        category="audio",
        display_name="Intel Smart Sound Technology Drivers",
        download_url="https://www.intel.com/content/www/us/en/support/detect.html",
        support_url="https://www.intel.com/content/www/us/en/support/detect.html",
        description="Pilotes Intel SST / HD Audio",
    ),
    # ── Chipset AMD ───────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="AMD",
        category="chipset",
        display_name="AMD Chipset Drivers",
        download_url="https://www.amd.com/en/support/download/drivers.html",
        support_url="https://www.amd.com/en/support",
        description="Pilotes chipset AMD (X670, B650, X570, B550…)",
    ),
    # ── Chipset Intel ─────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Intel",
        category="chipset",
        display_name="Intel Chipset INF Utility",
        download_url="https://www.intel.com/content/www/us/en/download/19347/chipset-inf-utility.html",
        support_url="https://www.intel.com/content/www/us/en/support/detect.html",
        description="Utilitaire Intel Chipset Device Software",
    ),
    # ── Stockage Intel (RST) ──────────────────────────────────────────
    DriverDownloadInfo(
        vendor="Intel",
        category="storage",
        display_name="Intel Rapid Storage Technology",
        download_url="https://www.intel.com/content/www/us/en/download/720755/intel-rapid-storage-technology-driver-installation-software-with-intel-optane-memory.html",
        support_url="https://www.intel.com/content/www/us/en/support/detect.html",
        description="Pilotes Intel RST / VMD / Optane",
    ),
    # ── Stockage AMD ──────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="AMD",
        category="storage",
        display_name="AMD RAID / NVMe Drivers",
        download_url="https://www.amd.com/en/support/download/drivers.html",
        support_url="https://www.amd.com/en/support",
        description="Pilotes AMD SATA / NVMe RAID",
    ),
    # ── USB ASMedia ───────────────────────────────────────────────────
    DriverDownloadInfo(
        vendor="ASMedia",
        category="usb",
        display_name="ASMedia USB 3.x Host Controller Drivers",
        download_url="https://www.asmedia.com.tw/product/MOYYQfgsqI7xRnk2/bJoYQ09sQn4yRwE3",
        support_url="https://www.asmedia.com.tw/",
        description="Pilotes ASMedia USB 3.0/3.1/3.2",
    ),
    # ── Réseau Wi-Fi Realtek (USB) ────────────────────────────────────
    DriverDownloadInfo(
        vendor="Realtek",
        category="usb",
        display_name="Realtek USB WiFi / Bluetooth Drivers",
        download_url="https://www.realtek.com/Download/List?cate_id=585",
        support_url="https://www.realtek.com/Download",
        description="Pilotes Realtek USB Wi-Fi / Bluetooth",
    ),
]


def get_download_info(vendor: str, category: str) -> DriverDownloadInfo | None:
    """Trouve le lien de téléchargement pour un vendor + catégorie."""
    vendor_lower = vendor.lower()
    for entry in _DOWNLOAD_DB:
        if entry.vendor.lower() == vendor_lower and entry.category == category:
            return entry
    # Fallback : même vendor, catégorie différente (page support générale)
    for entry in _DOWNLOAD_DB:
        if entry.vendor.lower() == vendor_lower:
            return entry
    return None


def get_all_download_info() -> list[DriverDownloadInfo]:
    return list(_DOWNLOAD_DB)


# ═══════════════════════════════════════════════════════════════════════════
#  Pages support constructeur (fallback)
# ═══════════════════════════════════════════════════════════════════════════

VENDOR_SUPPORT_PAGES: dict[str, str] = {
    "NVIDIA": "https://www.nvidia.com/Download/index.aspx",
    "AMD": "https://www.amd.com/en/support",
    "Intel": "https://www.intel.com/content/www/us/en/support/detect.html",
    "Realtek": "https://www.realtek.com/Download",
    "Broadcom": "https://www.broadcom.com/support/download-search",
    "Qualcomm Atheros": "https://www.killernetworking.com/support/downloads",
    "ASMedia": "https://www.asmedia.com.tw/",
    "Microsoft": "https://www.catalog.update.microsoft.com/",
}


def get_vendor_support_url(vendor: str) -> str:
    """Renvoie l'URL de la page support du constructeur."""
    for key, url in VENDOR_SUPPORT_PAGES.items():
        if key.lower() == vendor.lower():
            return url
    return ""
