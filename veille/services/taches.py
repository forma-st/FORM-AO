"""Lancement des traitements longs (récupération du DCE, analyse, mémoire) en arrière-plan.

Usage interne, peu d'utilisateurs : un simple thread suffit. Le statut est suivi
dans la base (EN_COURS / OK / ERREUR) et la page se rafraîchit toute seule.

Un redémarrage du serveur interrompt les threads : ``liberer_taches_bloquees`` repasse
en erreur les traitements restés « en cours » bien au-delà de leur durée normale,
pour que l'utilisateur puisse les relancer.
"""

import logging
import threading
from datetime import timedelta

from django.db import close_old_connections
from django.utils import timezone

log = logging.getLogger("veille.taches")

# Durées au-delà desquelles un traitement « en cours » est considéré comme interrompu.
DUREE_MAX_ANALYSE = timedelta(minutes=30)  # appel limité à 15 minutes
DUREE_MAX_MEMOIRE = timedelta(minutes=60)
MESSAGE_INTERROMPU = "Traitement interrompu (redémarrage du serveur ou du Mac). Relancez-le."


def lancer(fonction, *args, **kwargs) -> threading.Thread:
    def cible():
        close_old_connections()
        try:
            fonction(*args, **kwargs)
        except Exception:  # noqa: BLE001 - un thread ne doit jamais mourir en silence
            log.exception("Tâche en arrière-plan %s en échec", getattr(fonction, "__name__", fonction))
        finally:
            close_old_connections()

    t = threading.Thread(target=cible, daemon=True, name=f"formao-{getattr(fonction, '__name__', 'tache')}")
    t.start()
    return t


def liberer_taches_bloquees() -> int:
    """Passe en erreur les analyses et mémoires restés « en cours » trop longtemps."""
    from ..models import AnalyseDCE, AvisMarche, Memoire

    maintenant = timezone.now()
    n = AnalyseDCE.objects.filter(statut="EN_COURS", cree_le__lt=maintenant - DUREE_MAX_ANALYSE).update(
        statut="ERREUR", erreur=MESSAGE_INTERROMPU
    )
    n += Memoire.objects.filter(statut="EN_COURS", cree_le__lt=maintenant - DUREE_MAX_MEMOIRE).update(
        statut="ERREUR", erreur=MESSAGE_INTERROMPU
    )
    n += AvisMarche.objects.filter(
        dce_statut="EN_COURS", dce_recupere_le__lt=maintenant - AvisMarche.DUREE_MAX_RECUPERATION
    ).update(dce_statut="ERREUR", dce_message=MESSAGE_INTERROMPU)
    if n:
        log.warning("%s traitement(s) interrompu(s) remis en erreur.", n)
    return n
