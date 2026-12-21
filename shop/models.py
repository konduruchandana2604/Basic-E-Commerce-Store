from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Product(models.Model):
	name = models.CharField(max_length=160)
	slug = models.SlugField(unique=True)
	category = models.CharField(max_length=80, blank=True)
	description = models.TextField()
	price = models.DecimalField(max_digits=10, decimal_places=2)
	image_url = models.URLField(blank=True)
	stock = models.PositiveIntegerField(default=0)
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return self.name

	def get_absolute_url(self):
		return reverse('shop:product_detail', args=[self.slug])


class Order(models.Model):
	class Status(models.TextChoices):
		PLACED = 'placed', 'Placed'
		PROCESSING = 'processing', 'Processing'
		SHIPPED = 'shipped', 'Shipped'
		CANCELLED = 'cancelled', 'Cancelled'

	user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders')
	full_name = models.CharField(max_length=160)
	email = models.EmailField()
	address = models.CharField(max_length=240)
	city = models.CharField(max_length=100)
	postal_code = models.CharField(max_length=24)
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLACED)
	total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f'Order {self.pk} - {self.user.username}'


class OrderItem(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
	product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
	product_name = models.CharField(max_length=160)
	unit_price = models.DecimalField(max_digits=10, decimal_places=2)
	quantity = models.PositiveIntegerField()

	@property
	def line_total(self):
		return self.unit_price * self.quantity

	def __str__(self):
		return f'{self.quantity} x {self.product_name}'
