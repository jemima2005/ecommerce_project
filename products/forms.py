# products/forms.py
from django import forms
from .models import Produit

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ['nom', 'description', 'prix', 'image', 'categorie', 'etiquettes']
        labels = {
            'nom': 'Nom du produit',
            'prix': 'Prix (FCFA)',
            'categorie': 'Catégorie',
            'etiquettes': 'Étiquettes',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # ✅ Menu déroulant de 1000 à 100000 FCFA, par pas de 1000
        self.fields['prix'].widget = forms.Select(
            choices=[(i, f"{i} FCFA") for i in range(1000, 100001, 1000)]
        )