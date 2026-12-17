
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from products.models import Product
from products.serializers import ProductSerializer
from products.pagination import ProductPagination

from orders.models import OrderItem
from .permissions import IsSeller
from .serializers import SellerOrderItemSerializer


class SellerProductListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, IsSeller]
    pagination_class = ProductPagination

    def get_queryset(self):
        return Product.objects.filter(
            seller=self.request.user
        ).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class SellerProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, IsSeller]

    def get_queryset(self):
        return Product.objects.filter(
            seller=self.request.user
        )


class SellerOrderListAPIView(generics.ListAPIView):
    serializer_class = SellerOrderItemSerializer
    permission_classes = [IsAuthenticated, IsSeller]

    def get_queryset(self):
        return OrderItem.objects.filter(
            seller=self.request.user
        ).select_related(
            'order',
            'order__user',
            'product'
        ).order_by('-created_at')


class SellerOrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated, IsSeller]

    def patch(self, request, pk):
        try:
            order_item = OrderItem.objects.get(
                id=pk,
                seller=request.user
            )
        except OrderItem.DoesNotExist:
            return Response(
                {'error': 'Order item not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        new_status = request.data.get('status')

        allowed_statuses = {
            'placed': 'shipped',
            'shipped': 'delivered'
        }

        expected_status = allowed_statuses.get(order_item.status)

        if new_status != expected_status:
            return Response(
                {
                    'error': (
                        'Invalid status update. Orders must move '
                        'from placed to shipped and then delivered.'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update the individual order item.
        order_item.status = new_status
        order_item.save(update_fields=['status'])

        # Get all items belonging to this main order.
        order = order_item.order
        item_statuses = list(
            order.items.values_list('status', flat=True)
        )

        # Update the main order based on its slowest item.
        if all(item_status == 'delivered' for item_status in item_statuses):
            order.status = 'delivered'

            # COD payment is completed after delivery.
            if order.payment_method == 'COD':
                order.is_paid = True

        elif all(item_status == 'cancelled' for item_status in item_statuses):
            order.status = 'cancelled'

        elif any(item_status == 'placed' for item_status in item_statuses):
            order.status = 'placed'

        elif any(item_status == 'shipped' for item_status in item_statuses):
            order.status = 'shipped'

        order.save(update_fields=['status', 'is_paid', 'updated_at'])

        return Response(
            {
                'message': 'Order status updated successfully.',
                'order_item': SellerOrderItemSerializer(order_item).data,
                'order_status': order.status,
                'is_paid': order.is_paid
            },
            status=status.HTTP_200_OK
        )
