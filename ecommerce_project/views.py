from django.shortcuts import render
from products.models import Produit

def home(request):
    # ✅ Récupère les 8 derniers produits ajoutés
    produits_recents = Produit.objects.order_by('-date_ajout')[:8]
    dernier_produit = Produit.objects.order_by('-date_ajout').first()

    return render(request, 'index.html', {
        'produits': produits_recents,
        'dernier_produit': dernier_produit
    })
