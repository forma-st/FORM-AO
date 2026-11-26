"""Connexion protégée contre les essais de mots de passe à répétition.

Après ``CONNEXION_ESSAIS_MAX`` échecs pour un même identifiant, la connexion à ce compte est
refusée pendant ``CONNEXION_BLOCAGE_SECONDES``. Le compteur vit dans le cache du serveur
(un seul processus gunicorn) : un redémarrage le remet à zéro, ce qui reste acceptable ici.
"""

import logging

from django import forms
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.core.cache import cache

log = logging.getLogger("veille.connexion")


def _cle(identifiant: str) -> str:
    return "connexion-echecs:" + (identifiant or "").strip().lower()[:150]


class FormulaireConnexion(AuthenticationForm):
    def clean(self):
        identifiant = self.data.get("username", "")
        if cache.get(_cle(identifiant), 0) >= settings.CONNEXION_ESSAIS_MAX:
            log.warning("Connexion refusée (compte temporairement bloqué) : %s", identifiant[:150])
            raise forms.ValidationError(
                "Trop d'essais infructueux : réessayez dans 15 minutes.", code="bloque"
            )
        try:
            donnees = super().clean()
        except forms.ValidationError:
            cle = _cle(identifiant)
            cache.add(cle, 0, settings.CONNEXION_BLOCAGE_SECONDES)
            try:
                n = cache.incr(cle)
            except ValueError:
                n = 1
                cache.set(cle, n, settings.CONNEXION_BLOCAGE_SECONDES)
            log.warning("Échec de connexion n°%s pour %s", n, identifiant[:150])
            raise
        cache.delete(_cle(identifiant))
        return donnees


class Connexion(LoginView):
    template_name = "veille/connexion.html"
    authentication_form = FormulaireConnexion
    redirect_authenticated_user = True
