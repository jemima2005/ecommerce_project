# products/urls.py
from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home, name='index'),
    path('', views.produit_list, name='product_list'),
    path('vendeur/dashboard/', views.vendeur_dashboard, name='vendeur_dashboard'),
    path('<int:produit_id>/', views.produit_detail, name='product_detail'),
    path('ajouter/', views.ajouter_produit, name='add_product'),
    path('modifier/<int:produit_id>/', views.modifier_produit, name='modifier_produit'),
    path('supprimer/<int:produit_id>/', views.supprimer_produit, name='supprimer_produit'),
]
