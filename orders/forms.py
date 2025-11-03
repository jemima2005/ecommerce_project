from django import forms
from .models import Commande


class CommandeForm(forms.ModelForm):
    """Formulaire pour confirmer et enregistrer une commande"""

    class Meta:
        model = Commande
        fields = [
            'adresse_livraison',
            'ville',
            'pays',
            'telephone',
            'email',
            'moyen_paiement',
        ]
        labels = {
            'adresse_livraison': 'Adresse de livraison',
            'ville': 'Ville',
            'pays': 'Pays',
            'telephone': 'Téléphone',
            'email': 'Adresse email',
            'moyen_paiement': 'Méthode de paiement',
        }
        widgets = {
            'adresse_livraison': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex : Cocody, Angré 7e tranche, rue des Jardins'
            }),
            'ville': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex : Abidjan'
            }),
            'pays': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex : Côte d’Ivoire'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+225 07 00 00 00 00'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'exemple@email.com'
            }),
            'moyen_paiement': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def clean_telephone(self):
        """Valider le format du numéro de téléphone"""
        tel = self.cleaned_data.get('telephone')
        if not tel.startswith('+225'):
            raise forms.ValidationError("Le numéro doit commencer par +225.")
        return tel
