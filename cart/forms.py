from django import forms
from .models import Order


class CartAddproductsForm(forms.Form):
    """
    🛒 Formulaire pour ajouter un produit au panier ou modifier la quantité.
    """
    quantity = forms.IntegerField(
        min_value=1,
        max_value=10,  # Limite pour éviter les abus
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control quantity-input',
            'min': '1',
            'max': '10',
        }),
        label="Quantité"
    )


class CheckoutForm(forms.ModelForm):
    """
    🧾 Formulaire de commande client (paiement et adresse).
    """
    terms_accepted = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="J'accepte les conditions générales de vente",
        error_messages={
            'required': "Veuillez accepter les conditions générales avant de continuer."
        }
    )

    class Meta:
        model = Order
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'address', 'postal_code', 'city', 'country',
            'payment_method', 'notes'
        ]
        labels = {
            'first_name': "Prénom",
            'last_name': "Nom",
            'email': "Adresse e-mail",
            'phone': "Téléphone",
            'address': "Adresse complète",
            'postal_code': "Code postal",
            'city': "Ville",
            'country': "Pays",
            'payment_method': "Méthode de paiement",
            'notes': "Instructions de livraison (facultatif)"
        }
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Entrez votre prénom'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Entrez votre nom'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Entrez votre adresse e-mail'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ex: +225 07 00 00 00 00'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Rue, immeuble, étage...'
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ex: 00225'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Votre ville'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Votre pays',
                'value': 'Côte d’Ivoire'
            }),
            'payment_method': forms.RadioSelect(attrs={
                'class': 'form-check-input'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Indiquez ici des instructions spéciales (facultatif)...'
            }),
        }
