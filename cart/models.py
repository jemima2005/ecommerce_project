from django.db import models
from django.conf import settings
from products.models import Produit


class Cart(models.Model):
    """🛒 Panier d'achat"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Utilisateur"
    )
    session_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="ID de session (si visiteur non connecté)"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Panier"
        verbose_name_plural = "Paniers"

    def __str__(self):
        return f"Panier #{self.id}"

    @property
    def total_price(self):
        """💰 Calcule le total du panier"""
        return sum(item.total_price for item in self.items.all()) or 0

    @property
    def total_items(self):
        """🧾 Calcule le nombre total d’articles"""
        return sum(item.quantity for item in self.items.all()) or 0


class CartItem(models.Model):
    """Article du panier"""
    cart = models.ForeignKey(
        Cart, on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Panier"
    )
    produit = models.ForeignKey(
        Produit, on_delete=models.CASCADE,
        verbose_name="Produit"
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="Quantité")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Article du panier"
        verbose_name_plural = "Articles du panier"
        unique_together = ('cart', 'produit')

    def __str__(self):
        return f"{self.quantity} x {self.produit.nom}"

    @property
    def total_price(self):
        """Prix total de cet article"""
        return self.produit.prix * self.quantity


class Order(models.Model):
    """Commande client"""
    STATUS_CHOICES = (
        ('pending', 'En attente'),
        ('processing', 'En traitement'),
        ('shipped', 'Expédiée'),
        ('delivered', 'Livrée'),
        ('cancelled', 'Annulée'),
    )

    PAYMENT_CHOICES = (
        ('card', 'Carte bancaire'),
        ('paypal', 'PayPal'),
        ('cash', 'Paiement à la livraison'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Client")
    order_number = models.CharField(max_length=20, unique=True, verbose_name="Numéro de commande")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Statut")
    
    # 🧍 Informations client
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Téléphone")
    
    # 🏠 Adresse de livraison
    address = models.CharField(max_length=255, verbose_name="Adresse")
    city = models.CharField(max_length=100, verbose_name="Ville")
    postal_code = models.CharField(max_length=20, verbose_name="Code postal")
    country = models.CharField(max_length=100, verbose_name="Pays")

    # 💳 Paiement
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, verbose_name="Méthode de paiement")
    payment_id = models.CharField(max_length=150, blank=True, null=True, verbose_name="ID de paiement")
    paid = models.BooleanField(default=False, verbose_name="Payée")

    # 💰 Montants
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Frais de livraison")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière mise à jour")

    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ['-created_at']

    def __str__(self):
        return f"Commande #{self.order_number}"

    @property
    def total_price(self):
        """Total de la commande (articles + livraison)"""
        return sum(item.total_price for item in self.items.all()) + self.shipping_cost

    @property
    def total_items(self):
        """Nombre total d’articles dans la commande"""
        return sum(item.quantity for item in self.items.all())


class OrderItem(models.Model):
    """Article d'une commande"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Commande")
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, verbose_name="Produit")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Quantité")

    class Meta:
        verbose_name = "Article de commande"
        verbose_name_plural = "Articles de commande"

    def __str__(self):
        return f"{self.quantity} x {self.produit.nom} (Commande {self.order.order_number})"

    @property
    def total_price(self):
        """Prix total de cet article"""
        return self.price * self.quantity
