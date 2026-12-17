
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import get_object_or_404

from cart.models import Cart, CartItem
from .models import Order, OrderItem
from .serializers import OrderSerializer


class CheckoutAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        payment_method = request.data.get('payment_method')
        packaging = request.data.get('packaging')
        address = request.data.get('address')

        if payment_method not in ['COD', 'CARD']:
            return Response(
                {'error': 'Choose COD or CARD.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if packaging not in ['STANDARD', 'DISCREET']:
            return Response(
                {'error': 'Choose STANDARD or DISCREET packaging.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        required_fields = [
            'full_name',
            'phone',
            'address_line',
            'city',
            'state',
            'pincode'
        ]

        if not isinstance(address, dict):
            return Response(
                {'error': 'A valid address is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        for field in required_fields:
            if not address.get(field):
                return Response(
                    {'error': f'{field} is required.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        try:
            with transaction.atomic():

                cart = get_object_or_404(
                    Cart.objects.select_for_update(),
                    user=request.user
                )

                cart_items = list(
                    CartItem.objects.select_related(
                        'product',
                        'product__seller'
                    ).filter(cart=cart)
                )

                if not cart_items:
                    return Response(
                        {'error': 'Your cart is empty.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                for item in cart_items:
                    if item.product.availability != 'In Stock':
                        return Response(
                            {
                                'error':
                                f'{item.product.title} is out of stock.'
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                total_price = sum(
                    item.product.price * item.quantity
                    for item in cart_items
                )

                order = Order.objects.create(
                    user=request.user,
                    address=address,
                    payment_method=payment_method,
                    packaging=packaging,
                    total_price=total_price
                )

                for item in cart_items:
                    product = item.product

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        seller=product.seller,
                        product_title=product.title,
                        product_brand=product.brand,
                        product_unit=product.unit,
                        product_image=product.imageUrl,
                        price=product.price,
                        quantity=item.quantity
                    )

                CartItem.objects.filter(cart=cart).delete()

                serializer = OrderSerializer(order)

                return Response(
                    {
                        'message': 'Order placed successfully.',
                        'order': serializer.data
                    },
                    status=status.HTTP_201_CREATED
                )

        except Exception:
            return Response(
                {
                    'error':
                    'Unable to place order. Please try again.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class OrderListAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related('items').order_by('-created_at')

        serializer = OrderSerializer(orders, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class OrderDetailAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        order = get_object_or_404(
            Order.objects.prefetch_related('items'),
            id=pk,
            user=request.user
        )

        serializer = OrderSerializer(order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class OrderCancelAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                id=pk,
                user=request.user
            )

            items = list(
                order.items.select_for_update()
            )

            if not items or any(
                item.status != 'placed' for item in items
            ):
                return Response(
                    {
                        'error':
                        'This order cannot be cancelled.'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            for item in items:
                item.status = 'cancelled'
                item.save(update_fields=['status'])

            order.status = 'cancelled'
            order.save(
                update_fields=['status', 'updated_at']
            )

        return Response(
            {'message': 'Order cancelled successfully.'},
            status=status.HTTP_200_OK
        )
