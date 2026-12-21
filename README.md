# Morrow Supply

A small, functional Django storefront built with HTML, CSS, and vanilla JavaScript. It includes a searchable product catalog, detail pages, a session-based shopping bag, registration/login, order history, stock-aware checkout, and Django admin. SQLite is the local database.

## Requirements

- Python 3.10 or newer (the current project environment uses Python 3.14)
- A terminal and a browser

## Run locally

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. The sample catalog is safe to reseed; it updates the same eight sample products. Admin is at http://127.0.0.1:8000/admin/.

## Main routes

- `/` catalog, search, and category filter
- `/products/<slug>/` product details
- `/cart/` shopping bag and quantity controls
- `/register/` account creation
- `/login/` and `/logout/` authentication
- `/checkout/` signed-in checkout; creates a local order and reduces inventory
- `/orders/` signed-in order history
- `/admin/` manage products and order status

## How it is put together

1. `Product`, `Order`, and `OrderItem` in `shop/models.py` define the catalog and durable order records. Django's built-in `User` model stores accounts.
2. `shop/cart.py` reads product records into a session cart. Prices are always taken from the database, never trusted from browser input.
3. `shop/views.py` handles catalog, account, cart, and checkout requests. Checkout validates stock and creates the order and item snapshots in one database transaction.
4. Templates under `templates/` render the pages. `static/shop/store.css` provides the responsive design and `store.js` handles small client-side conveniences.
5. Django admin provides basic product and order operations without a separate dashboard.

## Verify

```bash
python manage.py check
python manage.py test
```

## Production checklist

This is a functional local/demo store, not a production payment system. Before deploying:

- Set `DEBUG=False`, load `SECRET_KEY` from environment variables, configure `ALLOWED_HOSTS`, HTTPS, secure cookies, and `CSRF_TRUSTED_ORIGINS`.
- Use PostgreSQL or another production database and run migrations as part of deployment.
- Integrate a payment provider such as Stripe or Adyen. Do not collect or store card details in this app; confirm paid orders through verified provider webhooks.
- Add shipping/tax calculation, confirmation email, refunds/cancellation workflow, and stock reservation policies as required by the business.
- Replace externally hosted demo product images with licensed, managed assets and consider local/static asset hosting.
- Add rate limiting, monitoring, backups, privacy/retention policies, and production-grade error reporting.

The current checkout intentionally records an order without charging a payment method, and shipping/tax are not calculated. That keeps the demo usable without implying a charge took place.