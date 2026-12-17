
from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'seller',
            'product_title',
            'product_brand',
            'product_unit',
            'product_image',
            'price',
            'quantity',
            'status',
        ]


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)
    can_cancel = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id',
            'user',
            'address',
            'payment_method',
            'packaging',
            'total_price',
            'status',
            'is_paid',
            'items',
            'can_cancel',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'user',
            'total_price',
            'status',
            'is_paid',
            'items',
            'can_cancel',
            'created_at',
        ]

    def get_can_cancel(self, obj):
        return (
            obj.status == 'placed'
            and obj.items.exists()
            and not obj.items.exclude(status='placed').exists()
        )
