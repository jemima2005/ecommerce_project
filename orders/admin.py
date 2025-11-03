from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse, path
from django.contrib import messages
from .models import Commande, CommandeProduit


class CommandeProduitInline(admin.TabularInline):
    """Affiche les produits dans chaque commande (inline admin)"""
    model = CommandeProduit
    extra = 0
    readonly_fields = ('produit', 'quantite', 'prix_unitaire', 'sous_total')
    can_delete = False

    def sous_total(self, obj):
        """Sous-total calculé pour chaque produit"""
        return f"{obj.sous_total} FCFA"
    sous_total.short_description = "Sous-total"


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    """Interface d'administration pour les commandes"""
    list_display = (
        'numero_commande',
        'client',
        'email',
        'statut_colore',
        'moyen_paiement',
        'total_affiche',
        'date_commande',
    )
    list_filter = ('statut', 'moyen_paiement', 'date_commande')
    search_fields = ('numero_commande', 'client__username', 'email')
    inlines = [CommandeProduitInline]
    readonly_fields = ('numero_commande', 'date_commande', 'date_mise_a_jour', 'total', 'frais_livraison', 'total_general')

    fieldsets = (
        ('Informations client', {
            'fields': ('client', 'email', 'telephone')
        }),
        ('Livraison', {
            'fields': ('adresse_livraison', 'ville', 'pays')
        }),
        ('Paiement', {
            'fields': ('moyen_paiement', 'frais_livraison')
        }),
        ('Commande', {
            'fields': ('numero_commande', 'statut', 'total', 'total_general')
        }),
        ('Dates', {
            'fields': ('date_commande', 'date_mise_a_jour')
        }),
    )

    def statut_colore(self, obj):
        """Affiche le statut avec des couleurs selon l’état"""
        couleurs = {
            'pending': '#f0ad4e',      # orange
            'processing': '#5bc0de',   # bleu clair
            'shipped': '#0275d8',      # bleu foncé
            'delivered': '#5cb85c',    # vert
            'cancelled': '#d9534f',    # rouge
        }
        couleur = couleurs.get(obj.statut, '#999')
        return format_html(
            f'<b style="color: {couleur};">{obj.get_statut_display()}</b>'
        )
    statut_colore.short_description = "Statut"

    def total_affiche(self, obj):
        """Formatage du total général"""
        return f"{obj.total_general} FCFA"
    total_affiche.short_description = "Total (avec livraison)"

    # ==== Actions personnalisées ====
    actions = ['marquer_en_traitement', 'marquer_expediee', 'marquer_livree', 'marquer_annulee']

    def marquer_en_traitement(self, request, queryset):
        updated = queryset.update(statut='processing')
        self.message_user(request, f"{updated} commande(s) passée(s) en traitement.")
    marquer_en_traitement.short_description = "Marquer comme 'En traitement'"

    def marquer_expediee(self, request, queryset):
        updated = queryset.update(statut='shipped')
        self.message_user(request, f"{updated} commande(s) marquée(s) comme expédiée(s).")
    marquer_expediee.short_description = "Marquer comme 'Expédiée'"

    def marquer_livree(self, request, queryset):
        updated = queryset.update(statut='delivered')
        self.message_user(request, f"{updated} commande(s) livrée(s) avec succès.")
    marquer_livree.short_description = "Marquer comme 'Livrée'"

    def marquer_annulee(self, request, queryset):
        updated = queryset.update(statut='cancelled')
        self.message_user(request, f"{updated} commande(s) annulée(s).", level=messages.WARNING)
    marquer_annulee.short_description = "Marquer comme 'Annulée'"


@admin.register(CommandeProduit)
class CommandeProduitAdmin(admin.ModelAdmin):
    """Admin séparé pour les produits commandés"""
    list_display = ('commande', 'produit', 'quantite', 'prix_unitaire', 'sous_total_affiche')
    search_fields = ('commande__numero_commande', 'produit__nom')

    def sous_total_affiche(self, obj):
        return f"{obj.sous_total} FCFA"
    sous_total_affiche.short_description = "Sous-total"
