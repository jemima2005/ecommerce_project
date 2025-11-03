# cart/urls.py
from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [

    # 🧺 Gestion du panier
    path('', views.cart_detail, name='cart_detail'),  # Voir le panier
    path('add/<int:produit_id>/', views.add_to_cart, name='add_to_cart'),  # Ajouter un produit
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),  # Supprimer un article
    path('clear/', views.clear_cart, name='clear_cart'),  # Vider tout le panier
    path('update/<int:item_id>/', views.update_quantity, name='update_quantity'),  # Mettre à jour la quantité
    path('update-ajax/<int:item_id>/', views.update_quantity_ajax, name='update_quantity_ajax'),  # MAJ via AJAX

    # 💳 Processus de commande
    path('checkout/', views.checkout, name='checkout'),  # Validation de la commande
    path('order/<str:order_number>/', views.order_detail, name='order_detail'),  # Détail d'une commande
    path('orders/', views.order_list, name='order_list'),  # Liste des commandes
    path('orders/history/', views.order_history, name='order_history'),  # Historique filtré
    path('order/<str:order_number>/cancel/', views.order_cancel, name='order_cancel'),  # Annuler une commande
]
