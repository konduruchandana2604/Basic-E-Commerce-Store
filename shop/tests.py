from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Order, OrderItem, Product


class StorefrontTests(TestCase):
	def setUp(self):
		self.product = Product.objects.create(
			name='Everyday Cup',
			slug='everyday-cup',
			category='Kitchen',
			description='A sturdy ceramic cup.',
			price=Decimal('18.00'),
			stock=5,
		)

	def test_catalog_and_product_detail_render(self):
		response = self.client.get(reverse('shop:home'))
		self.assertContains(response, 'Everyday Cup')
		detail = self.client.get(self.product.get_absolute_url())
		self.assertContains(detail, 'A sturdy ceramic cup.')

	def test_cart_add_update_and_remove(self):
		self.client.post(reverse('shop:cart_add', args=[self.product.pk]))
		response = self.client.get(reverse('shop:cart'))
		self.assertContains(response, 'Everyday Cup')
		self.assertEqual(self.client.session['cart'][str(self.product.pk)], 1)

		self.client.post(reverse('shop:cart_update', args=[self.product.pk]), {'quantity': 3})
		self.assertEqual(self.client.session['cart'][str(self.product.pk)], 3)
		self.client.post(reverse('shop:cart_remove', args=[self.product.pk]))
		self.assertEqual(self.client.session['cart'], {})

	def test_checkout_requires_login_and_persists_order(self):
		self.client.post(reverse('shop:cart_add', args=[self.product.pk]))
		response = self.client.get(reverse('shop:checkout'))
		self.assertRedirects(response, f'{reverse("shop:login")}?next={reverse("shop:checkout")}')

		user = User.objects.create_user(username='buyer', password='Strong-pass-245')
		self.client.force_login(user)
		response = self.client.post(reverse('shop:checkout'), {
			'full_name': 'Taylor Buyer',
			'email': 'taylor@example.com',
			'address': '42 Market Street',
			'city': 'Portland',
			'postal_code': '97201',
		})

		self.assertRedirects(response, reverse('shop:orders'))
		order = Order.objects.get(user=user)
		line = OrderItem.objects.get(order=order)
		self.assertEqual(order.total, Decimal('18.00'))
		self.assertEqual((line.product_name, line.quantity), ('Everyday Cup', 1))
		self.product.refresh_from_db()
		self.assertEqual(self.product.stock, 4)
		self.assertEqual(self.client.session['cart'], {})

	def test_checkout_rejects_insufficient_stock_without_order(self):
		self.client.force_login(User.objects.create_user(username='buyer', password='Strong-pass-245'))
		self.client.post(reverse('shop:cart_add', args=[self.product.pk]))
		self.product.stock = 0
		self.product.save(update_fields=['stock'])

		response = self.client.post(reverse('shop:checkout'), {
			'full_name': 'Taylor Buyer',
			'email': 'taylor@example.com',
			'address': '42 Market Street',
			'city': 'Portland',
			'postal_code': '97201',
		})

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Stock changed while you were checking out')
		self.assertEqual(Order.objects.count(), 0)
		self.assertEqual(self.product.order_items.count(), 0)

	def test_registration_creates_and_logs_in_user(self):
		response = self.client.post(reverse('shop:register'), {
			'username': 'newbuyer',
			'email': 'newbuyer@example.com',
			'password1': 'Strong-pass-245',
			'password2': 'Strong-pass-245',
		})
		self.assertRedirects(response, reverse('shop:home'))
		self.assertTrue(User.objects.filter(username='newbuyer').exists())
		self.assertIn('_auth_user_id', self.client.session)
from django.test import TestCase

# Create your tests here.
