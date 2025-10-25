"""Locust load tests for the wine shop.

Usage:
  pip install locust
  cd django-wine-shop
  locust -f shop/tests/load/locustfile.py --host=http://127.0.0.1:8000
  Open http://localhost:8089 in your browser and start the test

This file keeps requests conservative (mostly GET) to avoid relying on unknown
form endpoints. It simulates browsing the homepage, catalog, cart and occasional
logins and checkout posts. Adjust tasks and weights to match target workload.
"""
from locust import HttpUser, task, between
import random


class WineShopUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # chance to login as normal user (to exercise auth flow)
        if random.random() < 0.5:
            self.login(username='ana', password='12345')

    def login(self, username, password):
        # Get login page first to get CSRF cookie if present
        try:
            self.client.get('/login/', name='GET /login/')
            # Try POST login (may require CSRF); keep conservative
            self.client.post('/login/', data={'username': username, 'password': password}, name='POST /login/')
        except Exception:
            pass

    @task(5)
    def index(self):
        self.client.get('/', name='GET /')

    @task(8)
    def catalog(self):
        self.client.get('/catalogo/', name='GET /catalogo/')

    @task(4)
    def view_cart(self):
        self.client.get('/carrito/', name='GET /carrito/')

    @task(3)
    def checkout(self):
        # simulate proceeding to checkout (GET then POST)
        try:
            self.client.get('/carrito/', name='GET /carrito/')
            self.client.post('/checkout/', data={'direccion': 'Calle Test 123', 'ciudad': 'Ciudad', 'codigo_postal': '12345'}, name='POST /checkout/')
        except Exception:
            pass

    @task(1)
    def admin_panel(self):
        # occasionally access admin (should be mostly blocked for anon users)
        self.client.get('/admin/', name='GET /admin/')

    @task(2)
    def random_product(self):
        # Try to access likely product detail pages by id — adjust max id as needed
        product_id = random.randint(1, 50)
        self.client.get(f'/producto/{product_id}/', name='GET /producto/[id]')
