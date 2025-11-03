from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse, path
from django.http import HttpResponseRedirect
from django.contrib import messages
from .models import Cart, CartItem, Order, OrderItem


# =============================
# 🧺 INLINE : ARTICLES DU PANIER
# =============================
class CartItemInline(admin.TabularInline):
    """Affiche les articles du panier dans la page admin du panier"""
    model = CartItem
    extra = 0
    fields = ('produit', 'quantity', 'total_price')
    readonly_fields = ('total_price',)

    def total_price(self, obj):
        """Affiche le prix total de chaque article"""
        if obj.produit and obj.quantity:
            return f"{obj.produit.prix * obj.quantity:.2f} FCFA"
        return "0 FCFA"
    total_price.short_description = "Prix total"


# =============================
# 🛒 ADMIN : PANIER
# =============================
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Gestion des paniers"""
    list_display = ('id', 'get_user_or_session', 'total_items', 'total_price_display', 'created_at', 'updated_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'session_id')
    readonly_fields = ('created_at', 'updated_at', 'total_price_display')
    inlines = [CartItemInline]

    def get_user_or_session(self, obj):
        """Affiche le nom de l’utilisateur ou l’ID de session"""
        if obj.user:
            return obj.user.username
        return f"Session : {obj.session_id[:10]}..."
    get_user_or_session.short_description = "Utilisateur / Session"

    def total_items(self, obj):
        """Nombre total d’articles dans le panier"""
        return obj.total_items
    total_items.short_description = "Articles"

    def total_price_display(self, obj):
        """Prix total du panier formaté"""
        return f"{obj.total_price:.2f} FCFA"
    total_price_display.short_description = "Total"


# =============================
# 🧾 INLINE : ARTICLES DE COMMANDE
# =============================
class OrderItemInline(admin.TabularInline):
    """Affiche les articles liés à une commande"""
    model = OrderItem
    extra = 0
    fields = ('produit', 'price', 'quantity', 'total_price')
    readonly_fields = ('total_price',)

    def total_price(self, obj):
        """Prix total pour cet article"""
        if obj.price and obj.quantity:
            return f"{obj.price * obj.quantity:.2f} FCFA"
        return "0 FCFA"
    total_price.short_description = "Prix total"


# =============================
# 💳 ADMIN : COMMANDES
# =============================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Administration complète des commandes"""

    list_display = (
        'order_number',
        'user_display',
        'customer_name',
        'status',                # ✅ ajouté
        'paid',                  # ✅ ajouté
        'status_display',
        'total_items',
        'total_price_display',
        'payment_method',
        'paid_display',
        'created_at',
        'action_buttons',  
    )

    list_editable = ('status', 'paid')  # ✅ doit être indenté ici
    list_filter = ('status', 'payment_method', 'paid', 'created_at')
    search_fields = ('order_number', 'user__username', 'first_name', 'last_name', 'email')
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Informations de commande', {
            'fields': ('order_number', 'user', 'status', 'paid')
        }),
        ('Informations client', {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        ('Adresse de livraison', {
            'fields': ('address', 'postal_code', 'city', 'country')
        }),
        ('Paiement', {
            'fields': ('payment_method', 'payment_id', 'shipping_cost', 'order_summary')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('order_number', 'created_at', 'updated_at', 'order_summary')
    inlines = [OrderItemInline]

    # =============================
    # 🧠 Fonctions logiques
    # =============================
    def user_display(self, obj):
        """Affiche l’utilisateur cliquable"""
        if obj.user:
            url = reverse('admin:account_user_change', args=[obj.user.id])
            return format_html('<a href="{}">{}</a>', url, obj.user.username)
        return "Utilisateur supprimé"
    user_display.short_description = "Client"

    def customer_name(self, obj):
        """Nom complet du client"""
        return f"{obj.first_name} {obj.last_name}"
    customer_name.short_description = "Nom"

    def total_items_display(self, obj):
        """Nombre d’articles"""
        return obj.total_items
    total_items_display.short_description = "Articles"

    def total_price_display(self, obj):
        """Prix total formaté"""
        return f"{obj.total_price:.2f} FCFA"
    total_price_display.short_description = "Total"

    def paid_display(self, obj):
        """Affiche visuellement le paiement"""
        if obj.paid:
            return format_html('<span style="color:green;"><i class="fas fa-check-circle"></i> Payé</span>')
        return format_html('<span style="color:orange;"><i class="fas fa-clock"></i> En attente</span>')
    paid_display.short_description = "Paiement"

    def status_display(self, obj):
        """Affiche le statut coloré"""
        color_map = {
            'pending': '#ffc107',
            'processing': '#17a2b8',
            'shipped': '#007bff',
            'delivered': '#28a745',
            'cancelled': '#dc3545',
        }
        label_map = {
            'pending': 'En attente',
            'processing': 'En traitement',
            'shipped': 'Expédiée',
            'delivered': 'Livrée',
            'cancelled': 'Annulée',
        }
        color = color_map.get(obj.status, '#6c757d')
        label = label_map.get(obj.status, obj.status)
        return format_html('<span style="color:{}; font-weight:bold;">{}</span>', color, label)
    status_display.short_description = "Statut"

    def order_summary(self, obj):
        """Résumé complet"""
        return format_html(
            "<strong>Articles :</strong> {} | <strong>Total :</strong> {} FCFA (livraison : {} FCFA)",
            obj.total_items,
            obj.total_price,
            obj.shipping_cost
        )
    order_summary.short_description = "Résumé"

    # =============================
    # ⚙️ Actions personnalisées
    # =============================
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:order_id>/mark-paid/', self.admin_site.admin_view(self.mark_paid), name='order_mark_paid'),
            path('<int:order_id>/mark-processing/', self.admin_site.admin_view(self.mark_processing), name='order_mark_processing'),
            path('<int:order_id>/mark-shipped/', self.admin_site.admin_view(self.mark_shipped), name='order_mark_shipped'),
            path('<int:order_id>/mark-delivered/', self.admin_site.admin_view(self.mark_delivered), name='order_mark_delivered'),
            path('<int:order_id>/mark-cancelled/', self.admin_site.admin_view(self.mark_cancelled), name='order_mark_cancelled'),
        ]
        return custom_urls + urls

    def mark_paid(self, request, order_id):
        """Marque la commande comme payée"""
        order = Order.objects.get(id=order_id)
        order.paid = True
        order.status = 'processing'
        order.save()
        messages.success(request, f"Commande #{order.order_number} marquée comme payée.")
        return HttpResponseRedirect(reverse("admin:cart_order_changelist"))

    def mark_processing(self, request, order_id):
        """Passe en traitement"""
        order = Order.objects.get(id=order_id)
        order.status = 'processing'
        if order.payment_method == 'bank_transfer' and not order.paid:
            order.paid = True
        order.save()
        messages.info(request, f"Commande #{order.order_number} en traitement.")
        return HttpResponseRedirect(reverse("admin:cart_order_changelist"))

    def mark_shipped(self, request, order_id):
        """Marque comme expédiée"""
        order = Order.objects.get(id=order_id)
        order.status = 'shipped'
        order.save()
        messages.info(request, f"Commande #{order.order_number} expédiée.")
        return HttpResponseRedirect(reverse("admin:cart_order_changelist"))

    def mark_delivered(self, request, order_id):
        """Marque comme livrée"""
        order = Order.objects.get(id=order_id)
        order.status = 'delivered'
        order.save()
        messages.success(request, f"Commande #{order.order_number} livrée.")
        return HttpResponseRedirect(reverse("admin:cart_order_changelist"))

    def mark_cancelled(self, request, order_id):
        """Annule la commande"""
        order = Order.objects.get(id=order_id)
        order.status = 'cancelled'
        order.save()
        messages.warning(request, f"Commande #{order.order_number} annulée.")
        return HttpResponseRedirect(reverse("admin:cart_order_changelist"))

    def action_buttons(self, obj):
        """Boutons rapides d’action"""
        actions = []
        if not obj.paid:
            actions.append(f'<a href="{reverse("admin:order_mark_paid", args=[obj.id])}" class="button" style="background-color:#28a745;color:white;">💳 Marquer payée</a>')
        if obj.status == 'pending':
            actions.append(f'<a href="{reverse("admin:order_mark_processing", args=[obj.id])}" class="button" style="background-color:#17a2b8;color:white;">⚙️ Traiter</a>')
        if obj.status == 'processing':
            actions.append(f'<a href="{reverse("admin:order_mark_shipped", args=[obj.id])}" class="button" style="background-color:#007bff;color:white;">📦 Expédier</a>')
        if obj.status == 'shipped':
            actions.append(f'<a href="{reverse("admin:order_mark_delivered", args=[obj.id])}" class="button" style="background-color:#28a745;color:white;">✅ Livrer</a>')
        if obj.status not in ['cancelled', 'delivered']:
            actions.append(f'<a href="{reverse("admin:order_mark_cancelled", args=[obj.id])}" class="button" style="background-color:#dc3545;color:white;">❌ Annuler</a>')
        return format_html(' '.join(actions))
    action_buttons.short_description = "Actions"

    class Media:
        css = {
            'all': ('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css',)
        }


# =============================
# 📦 ADMIN : ARTICLES DE COMMANDE
# =============================
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Articles appartenant à une commande"""
    list_display = ('id', 'order_link', 'produit', 'quantity', 'price', 'total_price_display')
    search_fields = ('order__order_number', 'produit__nom')

    def order_link(self, obj):
        """Lien vers la commande associée"""
        url = reverse('admin:cart_order_change', args=[obj.order.id])
        return format_html('<a href="{}">#{} ({})</a>', url, obj.order.order_number, obj.order.status)
    order_link.short_description = "Commande"

    def total_price_display(self, obj):
        """Prix total calculé"""
        return f"{obj.total_price:.2f} FCFA"
    total_price_display.short_description = "Total"
