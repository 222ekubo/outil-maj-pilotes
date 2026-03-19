#!/usr/bin/env python3
"""
Outil de Mise à Jour des Pilotes
=================================
Détecte les pilotes installés, vérifie s'ils sont à jour,
et fournit des liens de téléchargement vers les sites constructeur.

Usage:
    python main.py [options]

Options:
    --all       Afficher tous les périphériques (y compris chipset, etc.)
    --json      Sortie au format JSON
    --no-check  Ne pas vérifier les dernières versions en ligne
    --help      Afficher cette aide
"""

from __future__ import annotations

import argparse
import json
import sys

from scanner.hardware import scan_hardware, filter_important_devices
from updater.version_checker import check_all_versions
from updater.download_links import get_download_info, get_vendor_support_url
from ui.display import (
    console,
    print_banner,
    print_scanning,
    print_no_devices,
    print_device_summary,
    print_version_results,
    print_download_links,
    print_system_info,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Outil de détection et mise à jour des pilotes",
        add_help=True,
    )
    parser.add_argument(
        "--all", action="store_true",
        help="Afficher tous les périphériques (y compris chipset, bridges…)",
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Sortie au format JSON (pour intégration dans des scripts)",
    )
    parser.add_argument(
        "--no-check", action="store_true",
        help="Ne pas vérifier les dernières versions en ligne",
    )
    return parser.parse_args()


def export_json(results: list, devices: list) -> None:
    """Exporte les résultats au format JSON."""
    output = {
        "devices": [],
    }
    for r in results:
        dev = r.device
        dl_info = get_download_info(dev.vendor, dev.category)
        output["devices"].append({
            "name": dev.name,
            "category": dev.category,
            "vendor": dev.vendor,
            "vendor_id": dev.vendor_id,
            "device_id": dev.device_id,
            "driver": dev.driver,
            "installed_version": r.installed_version,
            "latest_version": r.latest_version,
            "is_up_to_date": r.is_up_to_date,
            "download_url": dl_info.download_url if dl_info else "",
            "support_url": (dl_info.support_url if dl_info
                           else get_vendor_support_url(dev.vendor)),
        })
    print(json.dumps(output, indent=2, ensure_ascii=False))


def main() -> int:
    args = parse_args()

    if not args.json:
        print_banner()
        print_system_info()
        print_scanning()

    # 1. Scanner le matériel
    with console.status("[bold cyan]Détection du matériel...[/]") if not args.json else _nullcontext():
        all_devices = scan_hardware()

    if not all_devices:
        if args.json:
            print(json.dumps({"devices": [], "error": "Aucun périphérique détecté"}, indent=2))
        else:
            print_no_devices()
        return 1

    # 2. Filtrer les périphériques importants
    devices = all_devices if args.all else filter_important_devices(all_devices)

    if not devices:
        if not args.json:
            console.print("[yellow]Aucun périphérique pertinent trouvé. "
                          "Essayez avec --all pour tout afficher.[/]")
        return 1

    if not args.json:
        print_device_summary(devices)

    # 3. Vérifier les versions
    if not args.no_check:
        if not args.json:
            with console.status("[bold cyan]Vérification des versions en ligne...[/]"):
                results = check_all_versions(devices)
        else:
            results = check_all_versions(devices)
    else:
        from updater.version_checker import VersionCheckResult
        results = [
            VersionCheckResult(
                device=dev,
                installed_version=dev.driver_version or "Non détecté",
                latest_version="Vérification désactivée",
                is_up_to_date=None,
            )
            for dev in devices
        ]

    # 4. Afficher les résultats
    if args.json:
        export_json(results, devices)
    else:
        print_version_results(results)
        print_download_links(results)

        # Résumé final
        total = len(results)
        up_to_date = sum(1 for r in results if r.is_up_to_date is True)
        outdated = sum(1 for r in results if r.is_up_to_date is False)
        unknown = sum(1 for r in results if r.is_up_to_date is None)

        console.print(f"[bold]Résumé :[/] {total} pilote(s) analysé(s) — "
                       f"[green]{up_to_date} à jour[/], "
                       f"[red]{outdated} à mettre à jour[/], "
                       f"[yellow]{unknown} à vérifier manuellement[/]")
        console.print()

    return 0


class _nullcontext:
    """Context manager qui ne fait rien (compat Python < 3.10)."""
    def __enter__(self):
        return self
    def __exit__(self, *_):
        pass


if __name__ == "__main__":
    sys.exit(main())
