from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # 👤 Côté client
    path('mes-commandes/', views.mes_commandes, name='mes_commandes'),
    path('commande/<str:numero_commande>/', views.detail_commande, name='detail_commande'),
    path('creer/', views.passer_commande, name='creer_commande'),
    path('annuler/<str:numero_commande>/', views.annuler_commande, name='annuler_commande'),

    # ⚙️ Côté admin
    path('admin/liste/', views.liste_commandes_admin, name='liste_commandes_admin'),
    path('admin/statut/<str:numero_commande>/<str:nouveau_statut>/', views.changer_statut_commande, name='changer_statut_commande'),
]
