from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from veille import views
from veille.connexion import Connexion

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("accueil/personnaliser/", views.accueil_personnaliser, name="accueil_personnaliser"),
    path("appels-offres/", views.tableau_de_bord, name="tableau"),
    path("appels-offres/ecarter-no-go/", views.ecarter_no_go, name="ecarter_no_go"),
    path("appels-offres/annuler-ecart/", views.annuler_ecart, name="annuler_ecart"),
    path("collecter/", views.collecter_maintenant, name="collecter"),
    path("avis/<int:pk>/", views.detail, name="detail"),
    path("avis/<int:pk>/decider/", views.decider, name="decider"),
    path("avis/<int:pk>/statut/", views.changer_statut, name="changer_statut"),
    path("avis/ajouter/", views.ajouter, name="ajouter"),
    path("pipeline/", views.pipeline, name="pipeline"),
    path("etat/", views.etat_traitements, name="etat_traitements"),
    path("coffre-fort/", views.coffre_fort, name="coffre_fort"),
    path("coffre-fort/<int:pk>/supprimer/", views.supprimer_piece, name="supprimer_piece"),
    path("profil/", views.profil, name="profil"),
    path("parametres/", views.parametres, name="parametres"),
    path("parametres/theme/", views.changer_theme, name="changer_theme"),
    path("parametres/tester-notification/", views.tester_notification, name="tester_notification"),
    path("appels-offres/renoter/", views.renoter_regles, name="renoter_regles"),
    path("avis/<int:pk>/reponse/", views.reponse, name="reponse"),
    path("avis/<int:pk>/document/<str:cle>/", views.document_genere, name="document_genere"),
    path("avis/<int:pk>/dossier.zip", views.dossier_zip, name="dossier_zip"),
    path("avis/<int:pk>/grille.xlsx", views.grille, name="grille"),
    path("dce/<int:pk>/supprimer/", views.supprimer_document, name="supprimer_document"),
    path("memoire/<int:pk>/", views.memoire_voir, name="memoire_voir"),
    path("memoire/<int:pk>/word/", views.memoire_docx, name="memoire_docx"),
    path("connexion/", Connexion.as_view(), name="connexion"),
    path("deconnexion/", auth_views.LogoutView.as_view(next_page="connexion"), name="deconnexion"),
    path("admin/", admin.site.urls),
    path("media/<path:chemin>", views.fichier_protege, name="fichier_protege"),
]
