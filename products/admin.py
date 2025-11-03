# products/admin.py
from django.contrib import admin
from .models import Produit, Categorie

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom',)
    search_fields = ('nom',)

@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prix', 'categorie', 'vendeur', 'date_ajout')
    list_filter = ('categorie', 'vendeur')
    search_fields = ('nom', 'description', 'etiquettes')
