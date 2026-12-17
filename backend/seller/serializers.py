
from rest_framework import serializers

from orders.models import OrderItem


class SellerOrderItemSerializer(serializers.ModelSerializer):

    order_id = serializers.IntegerField(
        source='order.id',
        read_only=True
    )

    customer = serializers.CharField(
        source='order.user.username',
        read_only=True
    )

    address = serializers.JSONField(
        source='order.address',
        read_only=True
    )

    payment_method = serializers.CharField(
        source='order.payment_method',
        read_only=True
    )

    packaging = serializers.CharField(
        source='order.packaging',
        read_only=True
    )

    class Meta:
        model = OrderItem

        fields = [
            'id',
            'order_id',
            'customer',
            'address',
            'payment_method',
            'packaging',
            'product_title',
            'product_brand',
            'product_unit',
            'product_image',
            'price',
            'quantity',
            'status',
        ]

        read_only_fields = fields
