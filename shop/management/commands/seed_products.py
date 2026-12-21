from django.core.management.base import BaseCommand

from shop.models import Product


PRODUCTS = [
    {
        'name': 'Everyday Cup', 'slug': 'everyday-cup', 'category': 'Kitchen',
        'description': 'A sturdy stoneware cup with an easy shape and a softly speckled glaze. Made for the first coffee and the last tea.',
        'price': '18.00', 'stock': 24,
        'image_url': 'https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Market Tote', 'slug': 'market-tote', 'category': 'Carry',
        'description': 'A dependable cotton canvas tote with reinforced handles and room for the market, a book, and the long way home.',
        'price': '32.00', 'stock': 18,
        'image_url': 'https://images.unsplash.com/photo-1590874103328-eac38a683ce7?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Sunday Candle', 'slug': 'sunday-candle', 'category': 'Home',
        'description': 'A clean-burning soy candle with notes of cedar, citrus peel, and the calm after rain. Poured in a reusable glass vessel.',
        'price': '26.00', 'stock': 30,
        'image_url': 'https://images.unsplash.com/photo-1603006905003-be475563bc59?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Field Notes Journal', 'slug': 'field-notes-journal', 'category': 'Paper',
        'description': 'A lay-flat, recycled-paper journal for lists, sketches, plans, and the thoughts that turn up between them.',
        'price': '15.00', 'stock': 40,
        'image_url': 'https://images.unsplash.com/photo-1531346878377-a5be20888e57?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Oak Serving Board', 'slug': 'oak-serving-board', 'category': 'Kitchen',
        'description': 'Solid oak with a smooth, food-safe finish. A useful board for chopping, sharing, and leaving out on the counter.',
        'price': '48.00', 'stock': 12,
        'image_url': 'https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Soft Knit Throw', 'slug': 'soft-knit-throw', 'category': 'Home',
        'description': 'A breathable cotton-blend throw with a relaxed knit, made for cool evenings and windows left open.',
        'price': '68.00', 'stock': 9,
        'image_url': 'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Daily Glass Set', 'slug': 'daily-glass-set', 'category': 'Kitchen',
        'description': 'Two balanced, durable tumblers that feel right in the hand. A quietly useful set for water, juice, or something sparkling.',
        'price': '24.00', 'stock': 20,
        'image_url': 'https://images.unsplash.com/photo-1548839140-29a749e1cf4d?auto=format&fit=crop&w=900&q=80',
    },
    {
        'name': 'Pocket Tool Pouch', 'slug': 'pocket-tool-pouch', 'category': 'Carry',
        'description': 'A compact waxed-canvas pouch with a brass zip. Keeps the small essentials in one easy-to-find place.',
        'price': '22.00', 'stock': 16,
        'image_url': 'https://images.unsplash.com/photo-1544816155-12df9643f363?auto=format&fit=crop&w=900&q=80',
    },
]


class Command(BaseCommand):
    help = 'Create or update the sample Morrow Supply catalog.'

    def handle(self, *args, **options):
        created = 0
        updated = 0
        for item in PRODUCTS:
            _, was_created = Product.objects.update_or_create(slug=item['slug'], defaults=item)
            created += was_created
            updated += not was_created
        self.stdout.write(self.style.SUCCESS(f'Catalog ready: {created} created, {updated} updated.'))