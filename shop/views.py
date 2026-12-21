from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.db.models import Q

from .cart import MAX_QUANTITY, get_cart
from .forms import CheckoutForm, RegistrationForm
from .models import Order, OrderItem, Product


def home(request):
    products = Product.objects.filter(is_active=True)
    category = request.GET.get('category', '').strip()
    query = request.GET.get('q', '').strip()
    if category:
        products = products.filter(category__iexact=category)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    categories = Product.objects.filter(is_active=True).order_by().values_list('category', flat=True).distinct()
    return render(request, 'shop/home.html', {
        'products': products,
        'categories': categories,
        'selected_category': category,
        'query': query,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, 'shop/product_detail.html', {'product': product})


def cart_detail(request):
    items, total = get_cart(request)
    return render(request, 'shop/cart.html', {'items': items, 'total': total})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if product.stock < 1:
        messages.error(request, 'This item is currently out of stock.')
    else:
        cart = request.session.get('cart', {})
        key = str(product.pk)
        try:
            current = int(cart.get(key, 0))
        except (TypeError, ValueError):
            current = 0
        cart[key] = min(product.stock, MAX_QUANTITY, current + 1)
        request.session['cart'] = cart
        messages.success(request, f'{product.name} added to your cart.')
    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('shop:cart')


@require_POST
def cart_update(request, product_id):
    cart = request.session.get('cart', {})
    key = str(product_id)
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    try:
        quantity = int(request.POST.get('quantity', '1'))
    except (TypeError, ValueError):
        quantity = 1
    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = min(quantity, product.stock, MAX_QUANTITY)
        if cart[key] == 0:
            cart.pop(key)
    request.session['cart'] = cart
    return redirect('shop:cart')


@require_POST
def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)
    request.session['cart'] = cart
    return redirect('shop:cart')


@login_required
def checkout(request):
    items, total = get_cart(request)
    if not items:
        messages.info(request, 'Your cart is empty.')
        return redirect('shop:home')
    form = CheckoutForm(request.POST or None, initial={'email': request.user.email})
    if request.method == 'POST' and form.is_valid():
        cart = request.session.get('cart', {})
        try:
            with transaction.atomic():
                products = {
                    str(product.pk): product
                    for product in Product.objects.select_for_update().filter(
                        pk__in=cart, is_active=True
                    )
                }
                order_lines = []
                order_total = Decimal('0.00')
                for product_id, raw_quantity in cart.items():
                    product = products.get(str(product_id))
                    quantity = min(MAX_QUANTITY, max(1, int(raw_quantity)))
                    if product is None or product.stock < quantity:
                        raise ValueError('Stock changed while you were checking out. Please review your cart.')
                    order_lines.append((product, quantity))
                    order_total += product.price * quantity

                order = Order.objects.create(
                    user=request.user,
                    total=order_total,
                    **form.cleaned_data,
                )
                OrderItem.objects.bulk_create([
                    OrderItem(
                        order=order,
                        product=product,
                        product_name=product.name,
                        unit_price=product.price,
                        quantity=quantity,
                    )
                    for product, quantity in order_lines
                ])
                for product, quantity in order_lines:
                    product.stock -= quantity
                    product.save(update_fields=['stock'])
        except (ValueError, InvalidOperation) as error:
            form.add_error(None, str(error))
        else:
            request.session['cart'] = {}
            messages.success(request, f'Order #{order.pk} placed successfully.')
            return redirect('shop:orders')
    return render(request, 'shop/checkout.html', {'form': form, 'items': items, 'total': total})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'shop/orders.html', {'orders': orders})


def register(request):
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Your account is ready.')
        return redirect('shop:home')
    return render(request, 'registration/register.html', {'form': form})

# Create your views here.
