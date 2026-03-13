from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import ElementPermission

MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Laptop Pro 15', 'price': 1299.99, 'category': 'Electronics', 'stock': 42},
    {'id': 2, 'name': 'Wireless Mouse', 'price': 29.99, 'category': 'Accessories', 'stock': 150},
    {'id': 3, 'name': 'USB-C Hub 7-in-1', 'price': 49.99, 'category': 'Accessories', 'stock': 88},
    {'id': 4, 'name': 'Mechanical Keyboard', 'price': 119.99, 'category': 'Accessories', 'stock': 30},
]

MOCK_STORES = [
    {'id': 1, 'name': 'Main Store', 'address': 'Moscow, Arbat st. 1', 'is_active': True},
    {'id': 2, 'name': 'Branch North', 'address': 'Moscow, Leningradsky pr. 80', 'is_active': True},
    {'id': 3, 'name': 'Branch South', 'address': 'Moscow, Varshavskoe sh. 125', 'is_active': False},
]

MOCK_ORDERS = [
    {'id': 1, 'user_id': 3, 'product_id': 1, 'quantity': 1, 'total': 1299.99, 'status': 'completed'},
    {'id': 2, 'user_id': 3, 'product_id': 2, 'quantity': 2, 'total': 59.98, 'status': 'processing'},
    {'id': 3, 'user_id': 2, 'product_id': 3, 'quantity': 1, 'total': 49.99, 'status': 'delivered'},
]


class ProductListView(APIView):
    permission_classes = [ElementPermission('products', 'read')]

    def get(self, request):
        return Response(MOCK_PRODUCTS)


class StoreListView(APIView):
    permission_classes = [ElementPermission('stores', 'read')]

    def get(self, request):
        return Response(MOCK_STORES)


class OrderListView(APIView):
    permission_classes = [ElementPermission('orders', 'read')]

    def get(self, request):
        return Response(MOCK_ORDERS)
