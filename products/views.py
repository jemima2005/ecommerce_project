from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Produit, Categorie
from .forms import ProduitForm


def home(request):
    # ✅ Affiche les produits récents et populaires
    produits_recents = Produit.objects.order_by('-date_ajout')[:8]
    produits_populaires = Produit.objects.all()[:8]  # à adapter si tu veux une vraie logique de popularité

    return render(request, 'index.html', {
        'produits': produits_recents,
        'populaires': produits_populaires,
    })



# 🛍️ Liste des produits
def produit_list(request):
    produits = Produit.objects.all()
    categories = Categorie.objects.all()
    categorie_id = request.GET.get('categorie')

    if categorie_id:
        produits = produits.filter(categorie_id=categorie_id)

    return render(request, 'products/product_list.html', {
        'produits': produits,
        'categories': categories
    })


# 🔎 Détail d’un produit
def produit_detail(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    return render(request, 'products/product_detail.html', {'produit': produit})


# 🧑‍💼 Tableau de bord vendeur
@login_required
def vendeur_dashboard(request):
    """Vue principale du vendeur"""
    if request.user.role != 'vendeur':
        messages.error(request, "Accès refusé : réservé aux vendeurs.")
        return redirect('index')

    produits = Produit.objects.filter(vendeur=request.user)
    return render(request, 'products/vendor_dashboard.html', {'produits': produits})


# ➕ Ajouter un produit
@login_required
def ajouter_produit(request):
    if request.user.role != 'vendeur':
        messages.error(request, "Seuls les vendeurs peuvent ajouter des produits.")
        return redirect('products:product_list')

    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES)
        if form.is_valid():
            produit = form.save(commit=False)
            produit.vendeur = request.user
            produit.save()
            messages.success(request, f"✅ Produit '{produit.nom}' ajouté avec succès !")
            return redirect('products:vendeur_dashboard')
    else:
        form = ProduitForm()

    return render(request, 'products/add_product.html', {'form': form})


# ✏️ Modifier un produit
@login_required
def modifier_produit(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id, vendeur=request.user)

    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES, instance=produit)
        if form.is_valid():
            form.save()
            messages.success(request, "Produit mis à jour avec succès.")
            return redirect('products:vendeur_dashboard')
    else:
        form = ProduitForm(instance=produit)

    return render(request, 'products/modifier_produit.html', {'form': form, 'produit': produit})


# ❌ Supprimer un produit
@login_required
def supprimer_produit(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id, vendeur=request.user)
    produit.delete()
    messages.warning(request, f"🗑️ Produit '{produit.nom}' supprimé.")
    return redirect('products:vendeur_dashboard')


@login_required
def supprimer_produit(request, produit_id):
    """
    Permet à un vendeur de supprimer l’un de ses produits.
    """
    produit = get_object_or_404(Produit, id=produit_id)

    # 🧩 Sécurité : seul le vendeur propriétaire peut supprimer
    if request.user != produit.vendeur:
        messages.error(request, "❌ Vous n'êtes pas autorisé à supprimer ce produit.")
        return redirect('products:product_list')

    produit.delete()
    messages.success(request, f"🗑️ Le produit « {produit.nom} » a été supprimé avec succès.")
    return redirect('products:vendeur_dashboard')