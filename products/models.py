# products/models.py
from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

    def __str__(self):
        return self.nom


class Produit(models.Model):
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    prix = models.PositiveIntegerField(verbose_name="Prix (FCFA)")
    image = models.ImageField(upload_to='produits/', blank=True, null=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True)
    vendeur = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'vendeur'})
    etiquettes = models.CharField(max_length=200, blank=True, help_text="Ex: électronique, sport, mode")
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_ajout']
        verbose_name = "Produit"
        verbose_name_plural = "Produits"

    def __str__(self):
        return self.nom
