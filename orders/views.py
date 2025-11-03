from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils.crypto import get_random_string
from .models import Commande, CommandeProduit
from .forms import CommandeForm
from products.models import Produit
from cart.models import Cart  # si tu utilises un modèle Cart


# ==========================================================
# 👩‍💻 Vérification des rôles
# ==========================================================
def is_admin(user):
    """Vérifie si l’utilisateur est administrateur"""
    return user.is_authenticated and getattr(user, 'role', None) == 'admin'


def is_client(user):
    """Vérifie si l’utilisateur est un client"""
    return user.is_authenticated and getattr(user, 'role', None) == 'client'


# ==========================================================
# 🧾 1️⃣ Liste des commandes (client)
# ==========================================================
@login_required
@user_passes_test(is_client)
def mes_commandes(request):
    """Affiche la liste des commandes du client connecté"""
    commandes = Commande.objects.filter(client=request.user).order_by('-date_commande')
    return render(request, 'orders/mes_commandes.html', {'commandes': commandes})


# ==========================================================
# 🔍 2️⃣ Détail d'une commande (client)
# ==========================================================
@login_required
@user_passes_test(is_client)
def detail_commande(request, numero_commande):
    """Affiche le détail d’une commande du client"""
    commande = get_object_or_404(Commande, numero_commande=numero_commande, client=request.user)
    produits = commande.produits.all()
    return render(request, 'orders/detail_commande.html', {
        'commande': commande,
        'produits': produits,
    })


# ==========================================================
# 💳 3️⃣ Créer une commande (formulaire classique)
# ==========================================================
@login_required
@user_passes_test(is_client)
def passer_commande(request):
    """Créer une commande à partir du panier du client"""
    cart = Cart.objects.filter(user=request.user).first()  # Récupère le panier du client

    if not cart or not cart.items.exists():
        messages.warning(request, "Votre panier est vide 🛒")
        return redirect('cart:cart_detail')

    form = CommandeForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        # 🔹 Étape 1 : création de la commande
        commande = form.save(commit=False)
        commande.client = request.user
        commande.numero_commande = get_random_string(10).upper()
        commande.total = 0  # initialisé à 0
        commande.save()

        # 🔹 Étape 2 : ajouter les produits du panier
        for item in cart.items.all():
            CommandeProduit.objects.create(
                commande=commande,
                produit=item.produit,
                quantite=item.quantity,
                prix_unitaire=item.produit.prix
            )

        # 🔹 Étape 3 : recalcul du total *après* avoir ajouté tous les produits
        commande.mettre_a_jour_total()

        # 🔹 Étape 4 : vider le panier
        cart.items.all().delete()

        messages.success(request, f"✅ Commande {commande.numero_commande} créée avec succès !")
        return redirect('orders:detail_commande', numero_commande=commande.numero_commande)

    return render(request, 'orders/creer_commande.html', {'form': form})



# ==========================================================
# ⚙️ 5️⃣ Liste et gestion des commandes (ADMIN)
# ==========================================================
@user_passes_test(is_admin)
def liste_commandes_admin(request):
    """Vue pour l’administrateur — liste de toutes les commandes"""
    commandes = Commande.objects.all().order_by('-date_commande')
    return render(request, 'orders/liste_commandes_admin.html', {'commandes': commandes})


@user_passes_test(is_admin)
def changer_statut_commande(request, numero_commande, nouveau_statut):
    """Changer le statut d'une commande (ADMIN)"""
    commande = get_object_or_404(Commande, numero_commande=numero_commande)
    commande.statut = nouveau_statut
    commande.save()
    messages.info(
        request,
        f"📦 Statut de la commande {commande.numero_commande} mis à jour en '{commande.get_statut_display()}'."
    )
    return redirect('orders:liste_commandes_admin')


# ==========================================================
# ❌ 6️⃣ Annuler une commande (client)
# ==========================================================
@login_required
@user_passes_test(is_client)
def annuler_commande(request, numero_commande):
    """Permet au client d'annuler sa commande si elle est encore en attente"""
    commande = get_object_or_404(Commande, numero_commande=numero_commande, client=request.user)

    if commande.statut != Commande.Statut.EN_ATTENTE:
        messages.warning(request, "⚠️ Cette commande ne peut plus être annulée.")
        return redirect('orders:detail_commande', numero_commande=commande.numero_commande)

    commande.statut = Commande.Statut.ANNULEE
    commande.save()
    messages.success(request, f"Commande {commande.numero_commande} annulée avec succès ❌")
    return redirect('orders:mes_commandes')
