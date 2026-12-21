from decimal import Decimal

from .models import Product


MAX_QUANTITY = 99


def get_cart(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(pk__in=cart, is_active=True)
    items = []
    for product in products:
        quantity = min(MAX_QUANTITY, max(1, int(cart.get(str(product.pk), 1))))
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': product.price * quantity,
        })
    items.sort(key=lambda item: item['product'].name)
    total = sum((item['line_total'] for item in items), Decimal('0.00'))
    return items, total