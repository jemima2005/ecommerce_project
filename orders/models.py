from django.db import models
from django.conf import settings
from products.models import Produit
from django.utils.translation import gettext_lazy as _
from django.utils.crypto import get_random_string

User = settings.AUTH_USER_MODEL


class Commande(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'pending', _('En attente')
        EN_TRAITEMENT = 'processing', _('En traitement')
        EXPEDIEE = 'shipped', _('Expédiée')
        LIVREE = 'delivered', _('Livrée')
        ANNULEE = 'cancelled', _('Annulée')

    class Paiement(models.TextChoices):
        CARTE = 'card', _('Carte bancaire')
        MOBILE_MONEY = 'mobile_money', _('Mobile Money')
        PAYPAL = 'paypal', _('PayPal')
        LIVRAISON = 'cod', _('Paiement à la livraison')

    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'})
    numero_commande = models.CharField(max_length=15, unique=True, editable=False)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE)
    moyen_paiement = models.CharField(max_length=20, choices=Paiement.choices, default=Paiement.LIVRAISON)

    adresse_livraison = models.CharField(max_length=255)
    ville = models.CharField(max_length=100)
    pays = models.CharField(max_length=100, default="Côte d'Ivoire")
    telephone = models.CharField(max_length=20)
    email = models.EmailField()

    frais_livraison = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    date_commande = models.DateTimeField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Commande {self.numero_commande} - {self.client}"

    def save(self, *args, **kwargs):
        if not self.numero_commande:
            self.numero_commande = get_random_string(10).upper()
        super().save(*args, **kwargs)

    @property
    def nombre_articles(self):
        return sum(item.quantite for item in self.produits.all())

    @property
    def total_general(self):
        return self.total + self.frais_livraison

    def mettre_a_jour_total(self):
        """Met à jour automatiquement le total de la commande"""
        total = sum(item.sous_total for item in self.produits.all())
        self.total = total
        self.save(update_fields=['total'])



class CommandeProduit(models.Model):
    """Les produits contenus dans une commande"""

    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='produits')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField(default=1)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantite} x {self.produit.nom} (Commande {self.commande.numero_commande})"

    @property
    def sous_total(self):
        """Retourne le sous-total de cet article"""
        return self.quantite * self.prix_unitaire
