#!/usr/bin/env bash
# Sauvegarde manuelle de FORM'AO (base + fichiers déposés, gardés 30 jours).
# La sauvegarde automatique appelle directement : .venv/bin/python manage.py sauvegarder
set -euo pipefail
cd "$(dirname "$0")/../.."
exec .venv/bin/python manage.py sauvegarder "$@"
