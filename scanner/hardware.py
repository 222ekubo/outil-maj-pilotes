"""
Détection matérielle multi-plateforme (Linux / Windows).
"""

import platform
import re
import subprocess
from dataclasses import dataclass, field


@dataclass
class HardwareDevice:
    """Représente un périphérique matériel détecté."""
    category: str          # gpu, network, audio, chipset, usb, storage, other
    name: str              # Nom lisible du périphérique
    vendor: str            # Fabricant (NVIDIA, AMD, Intel, Realtek…)
    vendor_id: str = ""    # PCI/USB vendor ID (ex: "10de")
    device_id: str = ""    # PCI/USB device ID (ex: "2204")
    subsystem: str = ""    # Sous-système
    driver: str = ""       # Nom du pilote noyau/système
    driver_version: str = ""  # Version du pilote installé
    bus_type: str = ""     # pci, usb, etc.
    pci_slot: str = ""     # Slot PCI (ex: "00:02.0")
    extra: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Correspondances vendor_id → nom lisible
# ---------------------------------------------------------------------------
VENDOR_NAMES = {
    "10de": "NVIDIA",
    "1002": "AMD",
    "8086": "Intel",
    "10ec": "Realtek",
    "14e4": "Broadcom",
    "168c": "Qualcomm Atheros",
    "1969": "Qualcomm Atheros",
    "17aa": "Lenovo",
    "1b21": "ASMedia",
    "1b73": "Fresco Logic",
    "1d6b": "Linux Foundation",
    "0bda": "Realtek",
    "8087": "Intel",
    "0cf3": "Qualcomm Atheros",
    "0489": "Foxconn",
    "13d3": "IMC Networks",
    "04f2": "Chicony Electronics",
    "5986": "Sunplus / Acer",
    "1022": "AMD",
    "1028": "Dell",
    "1043": "ASUS",
    "1458": "Gigabyte",
    "1462": "MSI",
    "1849": "ASRock",
}

# Mots-clés pour classifier les catégories PCI
_CATEGORY_KEYWORDS = {
    "gpu": ["vga", "3d controller", "display controller"],
    "network": ["ethernet", "network", "wi-fi", "wifi", "wireless"],
    "audio": ["audio", "sound", "hd audio", "multimedia audio"],
    "storage": ["sata", "nvme", "ahci", "raid", "scsi", "mass storage"],
    "chipset": ["isa bridge", "host bridge", "pci bridge", "smbus",
                "system peripheral", "signal processing"],
    "usb": ["usb controller", "xhci", "ehci", "ohci"],
}


def _classify_device(description: str) -> str:
    desc_lower = description.lower()
    for category, keywords in _CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in desc_lower:
                return category
    return "other"


def _run(cmd: list[str], timeout: int = 10) -> str:
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        return result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return ""


# ═══════════════════════════════════════════════════════════════════════════
#  Linux
# ═══════════════════════════════════════════════════════════════════════════

def _scan_linux_pci() -> list[HardwareDevice]:
    """Parse lspci -vmm -nn pour lister les périphériques PCI."""
    raw = _run(["lspci", "-vmm", "-nn"])
    if not raw:
        return []

    devices: list[HardwareDevice] = []
    blocks = raw.split("\n\n")

    for block in blocks:
        info: dict[str, str] = {}
        for line in block.strip().splitlines():
            if ":" in line:
                key, _, val = line.partition(":")
                info[key.strip()] = val.strip()

        slot = info.get("Slot", "")
        class_desc = info.get("Class", info.get("Device", ""))
        vendor_str = info.get("Vendor", "")
        device_str = info.get("Device", "")
        driver_name = info.get("Driver", "")

        # Extraire vendor_id et device_id depuis les crochets [xxxx]
        vid_match = re.search(r'\[([0-9a-fA-F]{4})\]', vendor_str)
        did_match = re.search(r'\[([0-9a-fA-F]{4})\]', device_str)
        vendor_id = vid_match.group(1) if vid_match else ""
        device_id = did_match.group(1) if did_match else ""

        # Nettoyage du nom
        vendor_clean = re.sub(r'\s*\[[^\]]*\]', '', vendor_str).strip()
        device_clean = re.sub(r'\s*\[[^\]]*\]', '', device_str).strip()

        vendor_name = VENDOR_NAMES.get(vendor_id.lower(), vendor_clean)
        category = _classify_device(class_desc + " " + device_clean)

        name = device_clean if device_clean else class_desc
        if vendor_name and not name.lower().startswith(vendor_name.lower()):
            name = f"{vendor_name} {name}"

        devices.append(HardwareDevice(
            category=category,
            name=name,
            vendor=vendor_name,
            vendor_id=vendor_id.lower(),
            device_id=device_id.lower(),
            driver=driver_name,
            bus_type="pci",
            pci_slot=slot,
        ))

    return devices


def _scan_linux_usb() -> list[HardwareDevice]:
    """Parse lsusb -v (version simplifiée) pour lister les périphériques USB."""
    raw = _run(["lsusb"])
    if not raw:
        return []

    devices: list[HardwareDevice] = []
    for line in raw.splitlines():
        # Bus 001 Device 003: ID 10ec:8168 Realtek Semiconductor ...
        m = re.match(
            r'Bus\s+\d+\s+Device\s+\d+:\s+ID\s+([0-9a-fA-F]{4}):([0-9a-fA-F]{4})\s+(.*)',
            line
        )
        if not m:
            continue
        vid, did, desc = m.group(1), m.group(2), m.group(3).strip()
        vendor_name = VENDOR_NAMES.get(vid.lower(), desc.split()[0] if desc else "Unknown")

        devices.append(HardwareDevice(
            category=_classify_device(desc),
            name=desc or f"USB Device {vid}:{did}",
            vendor=vendor_name,
            vendor_id=vid.lower(),
            device_id=did.lower(),
            bus_type="usb",
        ))

    return devices


def _get_linux_driver_version(device: HardwareDevice) -> str:
    """Utilise modinfo pour récupérer la version du pilote noyau."""
    if not device.driver:
        # Tenter de trouver le driver via /sys
        if device.pci_slot:
            driver_link = f"/sys/bus/pci/devices/0000:{device.pci_slot}/driver"
            import os
            if os.path.islink(driver_link):
                device.driver = os.path.basename(os.readlink(driver_link))

    if not device.driver:
        return ""

    raw = _run(["modinfo", device.driver])
    for line in raw.splitlines():
        if line.startswith("version:"):
            return line.split(":", 1)[1].strip()
    return ""


def scan_linux() -> list[HardwareDevice]:
    devices = _scan_linux_pci() + _scan_linux_usb()
    for dev in devices:
        dev.driver_version = _get_linux_driver_version(dev)
    return devices


# ═══════════════════════════════════════════════════════════════════════════
#  Windows
# ═══════════════════════════════════════════════════════════════════════════

_WIN_CATEGORY_MAP = {
    "display": "gpu",
    "net": "network",
    "media": "audio",
    "hdc": "storage",
    "usb": "usb",
    "system": "chipset",
}


def _scan_windows() -> list[HardwareDevice]:
    """Utilise PowerShell / Get-PnpDevice pour scanner le matériel Windows."""
    ps_script = (
        "Get-PnpDevice -Status OK -Class Display,Net,Media,HDC,USB,System "
        "| Select-Object Class,FriendlyName,Manufacturer,DriverVersion,"
        "InstanceId,HardwareID "
        "| ConvertTo-Json -Depth 3"
    )
    raw = _run(["powershell", "-NoProfile", "-Command", ps_script], timeout=30)
    if not raw:
        # Fallback: wmic
        return _scan_windows_wmic()

    import json
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return _scan_windows_wmic()

    if isinstance(data, dict):
        data = [data]

    devices: list[HardwareDevice] = []
    for item in data:
        cls = (item.get("Class") or "").lower()
        category = _WIN_CATEGORY_MAP.get(cls, "other")
        name = item.get("FriendlyName", "Unknown Device")
        manufacturer = item.get("Manufacturer", "")
        driver_ver = item.get("DriverVersion", "")

        # Extraire vendor depuis le manufacturer
        vendor = _normalize_vendor(manufacturer)

        # Extraire vendor_id / device_id depuis HardwareID
        vid, did = "", ""
        hw_ids = item.get("HardwareID") or []
        if isinstance(hw_ids, str):
            hw_ids = [hw_ids]
        for hw_id in hw_ids:
            vm = re.search(r'VEN_([0-9A-Fa-f]{4})', hw_id)
            dm = re.search(r'DEV_([0-9A-Fa-f]{4})', hw_id)
            if vm:
                vid = vm.group(1).lower()
            if dm:
                did = dm.group(1).lower()
            if vid:
                break

        if vid and not vendor:
            vendor = VENDOR_NAMES.get(vid, manufacturer)

        devices.append(HardwareDevice(
            category=category,
            name=name,
            vendor=vendor,
            vendor_id=vid,
            device_id=did,
            driver=cls,
            driver_version=driver_ver,
            bus_type="pci" if "PCI" in str(hw_ids) else "other",
        ))

    return devices


def _scan_windows_wmic() -> list[HardwareDevice]:
    """Fallback WMIC pour les anciennes versions de Windows."""
    raw = _run([
        "wmic", "path", "Win32_PnPSignedDriver",
        "get", "DeviceName,DriverVersion,Manufacturer,DeviceClass,HardWareID",
        "/format:csv"
    ], timeout=30)
    if not raw:
        return []

    devices: list[HardwareDevice] = []
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if len(lines) < 2:
        return []

    headers = [h.strip().lower() for h in lines[0].split(",")]
    for line in lines[1:]:
        cols = line.split(",")
        row = dict(zip(headers, cols))
        name = row.get("devicename", "").strip()
        if not name:
            continue
        manufacturer = row.get("manufacturer", "").strip()
        vendor = _normalize_vendor(manufacturer)
        driver_ver = row.get("driverversion", "").strip()
        dev_class = row.get("deviceclass", "").lower()
        category = _WIN_CATEGORY_MAP.get(dev_class, "other")

        devices.append(HardwareDevice(
            category=category,
            name=name,
            vendor=vendor,
            driver_version=driver_ver,
        ))

    return devices


def _normalize_vendor(manufacturer: str) -> str:
    m = manufacturer.lower()
    if "nvidia" in m:
        return "NVIDIA"
    if "amd" in m or "advanced micro" in m:
        return "AMD"
    if "intel" in m:
        return "Intel"
    if "realtek" in m:
        return "Realtek"
    if "broadcom" in m:
        return "Broadcom"
    if "qualcomm" in m or "atheros" in m:
        return "Qualcomm Atheros"
    if "microsoft" in m:
        return "Microsoft"
    return manufacturer


# ═══════════════════════════════════════════════════════════════════════════
#  Point d'entrée public
# ═══════════════════════════════════════════════════════════════════════════

def scan_hardware() -> list[HardwareDevice]:
    """Détecte le matériel selon la plateforme courante."""
    system = platform.system()
    if system == "Linux":
        return scan_linux()
    elif system == "Windows":
        return _scan_windows()
    else:
        return []


def filter_important_devices(devices: list[HardwareDevice]) -> list[HardwareDevice]:
    """Filtre pour ne garder que les périphériques intéressants pour la mise à jour."""
    important_categories = {"gpu", "network", "audio", "storage", "usb"}
    seen = set()
    result = []
    for dev in devices:
        if dev.category not in important_categories:
            continue
        # Dédupliquer par vendor_id:device_id
        key = f"{dev.vendor_id}:{dev.device_id}:{dev.name}"
        if key in seen:
            continue
        seen.add(key)
        result.append(dev)
    return result
