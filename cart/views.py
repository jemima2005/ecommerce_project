from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from products.models import Produit
from .models import Cart, CartItem, Order, OrderItem
from django.utils.crypto import get_random_string
from decimal import Decimal
from .forms import CheckoutForm
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.http import JsonResponse
from django.views.decorators.http import require_POST


# ==========================================================
# 🧺 UTILITAIRE : obtenir ou créer un panier
# ==========================================================
def get_cart(request):
    """Obtenir ou créer un panier selon l’utilisateur connecté ou non"""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_id=request.session.session_key)
    return cart


# ==========================================================
# 🛒 DÉTAIL DU PANIER
# ==========================================================
def cart_detail(request):
    """Afficher le contenu du panier"""
    cart = get_cart(request)
    cart_items = cart.items.all()
    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'cart_items': cart_items
    })


# ==========================================================
# ➕ AJOUT AU PANIER
# ==========================================================
def add_to_cart(request, produit_id):
    """Ajouter un produit au panier"""
    produit = get_object_or_404(Produit, id=produit_id)
    cart = get_cart(request)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, produit=produit)
    if not created:
        cart_item.quantity += 1
    cart_item.save()

    messages.success(request, f"{produit.nom} a été ajouté au panier.")
    return redirect('cart:cart_detail')


# ==========================================================
# ➖ SUPPRESSION / VIDAGE DU PANIER
# ==========================================================
def remove_from_cart(request, item_id):
    """Supprimer un article du panier"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    messages.success(request, "Article supprimé du panier.")
    return redirect('cart:cart_detail')


def clear_cart(request):
    """Vider tout le panier"""
    cart = get_cart(request)
    cart.items.all().delete()
    messages.info(request, "Votre panier a été vidé.")
    return redirect('cart:cart_detail')


# ==========================================================
# 💳 CHECKOUT (VALIDATION DE COMMANDE)
# ==========================================================
@login_required
def checkout(request):
    """Procéder à la commande"""
    cart = get_cart(request)
    cart_items = cart.items.all()

    if not cart_items:
        messages.warning(request, "Votre panier est vide.")
        return redirect('cart:cart_detail')

    form = CheckoutForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        order = Order.objects.create(
            user=request.user,
            order_number=get_random_string(10).upper(),
            first_name=form.cleaned_data['first_name'],
            last_name=form.cleaned_data['last_name'],
            email=form.cleaned_data['email'],
            phone=form.cleaned_data['phone'],
            address=form.cleaned_data['address'],
            postal_code=form.cleaned_data['postal_code'],
            city=form.cleaned_data['city'],
            country=form.cleaned_data['country'],
            payment_method=form.cleaned_data['payment_method'],
            notes=form.cleaned_data.get('notes', ''),
            shipping_cost=Decimal('3000.00') if cart.total_price < 100000 else Decimal('0.00'),
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                produit=item.produit,
                quantity=item.quantity,
                price=item.produit.prix
            )

        # Vider le panier après la commande
        cart.items.all().delete()
        messages.success(request, f"Commande {order.order_number} enregistrée avec succès.")
        return redirect('cart:order_detail', order_number=order.order_number)

    return render(request, 'cart/checkout.html', {
        'form': form,
        'cart': cart,
        'cart_items': cart_items,
        'cart_total': cart.total_price
    })


# ==========================================================
# 📦 DÉTAIL ET LISTE DES COMMANDES
# ==========================================================
@login_required
def order_detail(request, order_number):
    """Voir le détail d’une commande"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    order_items = order.items.all()
    subtotal = sum(item.total_price for item in order_items)
    return render(request, 'cart/order_detail.html', {
        'order': order,
        'order_items': order_items,
        'subtotal': subtotal
    })


@login_required
def order_list(request):
    """Lister les commandes de l’utilisateur"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'cart/order_list.html', {'orders': orders})


@login_required
def order_history(request):
    """Historique des commandes filtré par statut"""
    filter_param = request.GET.get('filter', 'all')

    if filter_param == 'all':
        orders = Order.objects.filter(user=request.user)
    else:
        orders = Order.objects.filter(user=request.user, status=filter_param)

    paginator = Paginator(orders.order_by('-created_at'), 10)
    page = request.GET.get('page')

    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'cart/order_history.html', {
        'orders': page_obj,
        'page_obj': page_obj,
        'current_filter': filter_param
    })


# ==========================================================
# ❌ ANNULATION DE COMMANDE
# ==========================================================
@login_required
def order_cancel(request, order_number):
    """Annuler une commande en attente"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user, status='pending')

    if request.method == 'POST':
        order.status = 'cancelled'
        order.save()
        messages.success(request, f"Commande #{order.order_number} annulée.")
        return redirect('cart:order_detail', order_number=order.order_number)

    return redirect('cart:order_detail', order_number=order.order_number)


# ==========================================================
# 🧮 MISE À JOUR DES QUANTITÉS
# ==========================================================
def update_quantity(request, item_id):
    """Mettre à jour la quantité d’un article dans le panier"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    quantity = int(request.POST.get('quantity', 1))

    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, "Quantité mise à jour.")
    else:
        cart_item.delete()
        messages.info(request, "Article supprimé du panier.")

    return redirect('cart:cart_detail')


@require_POST
def update_quantity_ajax(request, item_id):
    """Mettre à jour la quantité via AJAX"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart = cart_item.cart
    quantity = int(request.POST.get('quantity', 1))

    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        item_total = cart_item.total_price
    else:
        item_total = 0
        cart_item.delete()

    cart_total = cart.total_price
    shipping = 0 if cart_total >= 100000 else 3000
    total_final = cart_total + shipping

    return JsonResponse({
        'status': 'success',
        'item_total': float(item_total),
        'cart_subtotal': float(cart_total),
        'cart_total': float(total_final),
        'shipping': 'Gratuit' if shipping == 0 else f"{shipping} FCFA",
        'is_free_shipping': shipping == 0,
    })
