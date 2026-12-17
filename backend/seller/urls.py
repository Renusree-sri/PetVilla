
from django.urls import path

from .views import (
    SellerProductListCreateAPIView,
    SellerProductDetailAPIView,
    SellerOrderListAPIView,
    SellerOrderStatusUpdateAPIView,
)

urlpatterns = [
    # Seller Products
    path(
        'products/',
        SellerProductListCreateAPIView.as_view(),
        name='seller-product-list-create'
    ),
    path(
        'products/<int:pk>/',
        SellerProductDetailAPIView.as_view(),
        name='seller-product-detail'
    ),

    # Seller Orders
    path(
        'orders/',
        SellerOrderListAPIView.as_view(),
        name='seller-order-list'
    ),
    path(
        'orders/<int:pk>/status/',
        SellerOrderStatusUpdateAPIView.as_view(),
        name='seller-order-status-update'
    ),
]
