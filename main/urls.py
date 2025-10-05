
from django.urls import path
from . import views

urlpatterns = [
     path('', views.home, name='home'),
     path('login/', views.login_view, name='login'),
     path('inscription/', views.inscription, name='inscription'),

     # Pages principales
     path('acceuil2/', views.acceuil2, name='acceuil2'),
     path('catalogue/', views.catalogue1, name='catalogue1'),
     path('about/', views.about, name='about'),
     
     # Gestion du panier
     path('panier/', views.panier_view, name='panier'),
     path('panier/ajouter/<int:produit_id>/', views.ajouter_au_panier, name='ajouter_au_panier'),
     path('panier/modifier/<int:ligne_id>/', views.modifier_ligne_panier, name='modifier_ligne_panier'),
     
     # Commandes et paiement
     path('commander/', views.passer_commande, name='passer_commande'),
     path('historique/', views.historique, name='historique'),
     path('commande/annuler/<int:commande_id>/', views.annuler_commande, name='annuler_commande'),
     path('payement/', views.payement, name='payement'),
     path('payement/<int:commande_id>/', views.payement, name='payement'),
     
     # Administration
     path('admin/dashboard/', views.daschboard, name='daschboard'),
     path('admin/produit/ajouter/', views.addarticle, name='addarticle'),
     path('admin/produit/supprimer/<int:produit_id>/', views.supprimer_produit, name='supprimer_produit'),
     path('admin/promotions/', views.promotions, name='promotions'),
     path('admin/promotion/supprimer/<int:promo_id>/', views.supprimer_promotion, name='supprimer_promotion'),
     path('admin/paniers/', views.panierad, name='panierad'),
     path('admin/utilisateurs/', views.listuser, name='listuser'),
     
     # IA et recommandations
     path('ia/', views.ia, name='ia'),
     path('recommandations/', views.recommander, name='recommander'),
     
     # Contact
     path('contact/', views.formmotif, name='formmotif'),
]
