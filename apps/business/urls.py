from django.urls import path

from .views import OrderListView, ProductListView, StoreListView

urlpatterns = [
    path('products', ProductListView.as_view(), name='products'),
    path('stores', StoreListView.as_view(), name='stores'),
    path('orders', OrderListView.as_view(), name='orders'),
]
