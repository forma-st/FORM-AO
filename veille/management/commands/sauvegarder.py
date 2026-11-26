"""Sauvegarde quotidienne : base de données (copie cohérente, vérifiée) + fichiers déposés.

Lancée chaque jour par launchd via le Python de l'application : macOS refuse à /bin/bash
lancé en arrière-plan l'accès au dossier Documents, pas à ce Python.
"""

import os
import sqlite3
import tarfile
import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

CONSERVATION_JOURS = 30


class Command(BaseCommand):
    help = "Sauvegarde la base et les fichiers déposés (conservés 30 jours)."

    def add_arguments(self, parser):
        parser.add_argument("destination", nargs="?", default=str(Path.home() / "Documents/FORMAO-sauvegardes"))
        parser.add_argument("--base", help="Fichier SQLite à sauvegarder (par défaut : celui de l'application)")

    def handle(self, *args, destination, **opts):
        os.umask(0o077)  # sauvegardes lisibles par ce seul compte
        dest = Path(destination).expanduser()
        dest.mkdir(parents=True, exist_ok=True)
        dest.chmod(0o700)
        jour = timezone.localdate().isoformat()

        base = dest / f"formao-{jour}.sqlite3"
        provisoire = base.with_suffix(".tmp")
        src = sqlite3.connect(opts.get("base") or settings.DATABASES["default"]["NAME"], timeout=60)
        dst = sqlite3.connect(provisoire)
        try:
            with dst:
                src.backup(dst)  # copie cohérente même si l'application écrit en même temps
            etat = dst.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            src.close()
            dst.close()
        if etat != "ok":
            provisoire.unlink(missing_ok=True)
            raise CommandError(f"Sauvegarde de la base corrompue : {etat}")
        provisoire.replace(base)

        media = Path(settings.MEDIA_ROOT)
        if media.is_dir():
            archive = dest / f"fichiers-{jour}.tgz"
            provisoire = archive.with_suffix(".tmp")
            with tarfile.open(provisoire, "w:gz") as tar:
                tar.add(media, arcname="media")
            provisoire.replace(archive)

        limite = time.time() - CONSERVATION_JOURS * 86400
        for f in dest.iterdir():
            if f.is_file() and f.name.startswith(("formao-", "fichiers-")) and f.stat().st_mtime < limite:
                f.unlink()
        self.stdout.write(f"{timezone.localtime():%Y-%m-%d %H:%M:%S} sauvegarde OK dans {dest}")
