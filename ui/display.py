"""
Affichage riche dans le terminal avec la bibliothèque Rich.
"""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from scanner.hardware import HardwareDevice
from updater.download_links import get_download_info, get_vendor_support_url
from updater.version_checker import VersionCheckResult


console = Console()

CATEGORY_LABELS = {
    "gpu": "Carte graphique (GPU)",
    "network": "Réseau / Wi-Fi",
    "audio": "Audio",
    "storage": "Stockage (SATA/NVMe)",
    "usb": "Contrôleur USB",
    "chipset": "Chipset",
    "other": "Autre",
}

CATEGORY_ICONS = {
    "gpu": "[bold magenta]GPU[/]",
    "network": "[bold cyan]NET[/]",
    "audio": "[bold green]AUD[/]",
    "storage": "[bold yellow]STO[/]",
    "usb": "[bold blue]USB[/]",
    "chipset": "[bold red]CHI[/]",
    "other": "[dim]---[/]",
}


def print_banner() -> None:
    banner_text = Text.from_markup(
        "[bold cyan]Outil de Mise à Jour des Pilotes[/]\n"
        "[dim]Détection matérielle · Vérification des versions · Liens constructeur[/]"
    )
    console.print(Panel(
        banner_text,
        box=box.DOUBLE_EDGE,
        border_style="cyan",
        padding=(1, 4),
    ))
    console.print()


def print_scanning() -> None:
    console.print("[bold yellow]Analyse du matériel en cours...[/]\n")


def print_no_devices() -> None:
    console.print(Panel(
        "[bold red]Aucun périphérique détecté.[/]\n"
        "Vérifiez que lspci/lsusb (Linux) ou PowerShell (Windows) sont disponibles.",
        border_style="red",
    ))


def print_device_summary(devices: list[HardwareDevice]) -> None:
    """Affiche un résumé des périphériques détectés."""
    table = Table(
        title="Périphériques détectés",
        box=box.ROUNDED,
        show_lines=True,
        title_style="bold white",
        header_style="bold cyan",
    )
    table.add_column("Type", width=5, justify="center")
    table.add_column("Catégorie", width=22)
    table.add_column("Périphérique", min_width=30)
    table.add_column("Fabricant", width=18)
    table.add_column("Pilote", width=18)
    table.add_column("Version", width=15)

    for dev in devices:
        icon = CATEGORY_ICONS.get(dev.category, CATEGORY_ICONS["other"])
        cat_label = CATEGORY_LABELS.get(dev.category, dev.category)
        version = dev.driver_version or "[dim]—[/]"
        driver = dev.driver or "[dim]—[/]"

        table.add_row(
            icon,
            cat_label,
            dev.name,
            f"[bold]{dev.vendor}[/]" if dev.vendor else "[dim]Inconnu[/]",
            driver,
            version,
        )

    console.print(table)
    console.print()


def print_version_results(results: list[VersionCheckResult]) -> None:
    """Affiche les résultats de vérification de version."""
    table = Table(
        title="État des pilotes",
        box=box.ROUNDED,
        show_lines=True,
        title_style="bold white",
        header_style="bold cyan",
    )
    table.add_column("Type", width=5, justify="center")
    table.add_column("Périphérique", min_width=30)
    table.add_column("Version installée", width=20)
    table.add_column("Dernière version", width=22)
    table.add_column("Statut", width=16, justify="center")

    for r in results:
        icon = CATEGORY_ICONS.get(r.device.category, CATEGORY_ICONS["other"])

        if r.is_up_to_date is True:
            status = "[bold green]✓ À jour[/]"
        elif r.is_up_to_date is False:
            status = "[bold red]✗ Mise à jour dispo[/]"
        else:
            status = "[bold yellow]? À vérifier[/]"

        installed = r.installed_version
        latest = r.latest_version
        if r.update_source:
            latest += f" [dim]({r.update_source})[/]"

        table.add_row(icon, r.device.name, installed, latest, status)

    console.print(table)
    console.print()


def print_download_links(results: list[VersionCheckResult]) -> None:
    """Affiche les liens de téléchargement cliquables pour chaque pilote."""
    table = Table(
        title="Liens de téléchargement des pilotes",
        box=box.ROUNDED,
        show_lines=True,
        title_style="bold white",
        header_style="bold cyan",
    )
    table.add_column("Type", width=5, justify="center")
    table.add_column("Fabricant", width=16)
    table.add_column("Description", min_width=30)
    table.add_column("Lien de téléchargement", min_width=40)

    seen_links: set[str] = set()

    for r in results:
        dev = r.device
        dl_info = get_download_info(dev.vendor, dev.category)

        if dl_info:
            key = f"{dl_info.vendor}:{dl_info.category}"
            if key in seen_links:
                continue
            seen_links.add(key)

            icon = CATEGORY_ICONS.get(dev.category, CATEGORY_ICONS["other"])
            table.add_row(
                icon,
                f"[bold]{dl_info.vendor}[/]",
                dl_info.display_name,
                f"[link={dl_info.download_url}][bold blue underline]{dl_info.download_url}[/][/link]",
            )
        else:
            # Fallback vers la page support
            support_url = get_vendor_support_url(dev.vendor)
            if support_url:
                key = f"{dev.vendor}:support"
                if key in seen_links:
                    continue
                seen_links.add(key)

                icon = CATEGORY_ICONS.get(dev.category, CATEGORY_ICONS["other"])
                table.add_row(
                    icon,
                    f"[bold]{dev.vendor}[/]",
                    f"Page support {dev.vendor}",
                    f"[link={support_url}][bold blue underline]{support_url}[/][/link]",
                )

    if not seen_links:
        console.print("[dim]Aucun lien de téléchargement trouvé pour les périphériques détectés.[/]")
        return

    console.print(table)
    console.print()

    # Note explicative
    console.print(Panel(
        "[bold]Astuce :[/] Les liens ci-dessus sont cliquables dans la plupart des terminaux.\n"
        "Maintenez [bold]Ctrl[/] (ou [bold]Cmd[/] sur macOS) et cliquez sur le lien pour l'ouvrir.\n\n"
        "[dim]Les versions les plus récentes sont vérifiées automatiquement quand une API "
        "constructeur est disponible (ex: NVIDIA). Pour les autres, visitez la page de "
        "téléchargement pour vérifier manuellement.[/]",
        border_style="blue",
        title="Info",
        title_align="left",
    ))
    console.print()


def print_system_info() -> None:
    """Affiche les informations système."""
    import platform

    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("Clé", style="bold cyan")
    table.add_column("Valeur")

    table.add_row("Système", platform.system())
    table.add_row("Version", platform.version())
    table.add_row("Machine", platform.machine())
    table.add_row("Processeur", platform.processor() or "N/A")

    if platform.system() == "Linux":
        try:
            import subprocess
            result = subprocess.run(
                ["uname", "-r"], capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                table.add_row("Noyau", result.stdout.strip())
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    console.print(Panel(table, title="Informations système", title_align="left",
                        border_style="dim", box=box.ROUNDED))
    console.print()
