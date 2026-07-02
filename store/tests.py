from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Product, Order, OrderItem, ShippingAddress

class ECommerceTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password123')
        
        self.product1 = Product.objects.create(
            name='Test Product 1',
            price=29.99,
            description='This is a description.',
            category='Tech'
        )
        self.product2 = Product.objects.create(
            name='Test Product 2',
            price=9.99,
            description='Another description.',
            category='Apparel'
        )

    def test_product_creation(self):
        """Test that products are created successfully in database"""
        self.assertEqual(self.product1.name, 'Test Product 1')
        self.assertEqual(self.product1.price, 29.99)
        self.assertEqual(str(self.product1), 'Test Product 1')
        self.assertEqual(self.product1.imageURL, '/static/images/placeholder.png')

    def test_store_view(self):
        """Test storefront loads and handles category filters"""
        response = self.client.get(reverse('store'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Product 1')
        self.assertContains(response, 'Test Product 2')
        
        # Test category filter
        response_filtered = self.client.get(reverse('store') + '?category=Tech')
        self.assertEqual(response_filtered.status_code, 200)
        self.assertContains(response_filtered, 'Test Product 1')
        self.assertNotContains(response_filtered, 'Test Product 2')

    def test_cart_access_restricted(self):
        """Test that cart access redirects anonymous users to login"""
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_authenticated_cart(self):
        """Test cart processes successfully when user is logged in"""
        self.client.login(username='testuser', password='password123')
        
        # Access cart
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 200)
        
        # Create order and order item
        order, created = Order.objects.get_or_create(customer=self.user, complete=False)
        OrderItem.objects.create(order=order, product=self.product1, quantity=2)
        
        self.assertEqual(order.get_cart_items, 2)
        self.assertEqual(order.get_cart_total, Decimal('59.98'))
        
        # Access cart again to check items rendered
        response = self.client.get(reverse('cart'))
        self.assertContains(response, 'Test Product 1')
        self.assertContains(response, '2')
