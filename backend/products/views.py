
from rest_framework import generics
from rest_framework.exceptions import NotAuthenticated, ValidationError
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Product
from .serializers import ProductSerializer
from .permissions import IsSellerOwnerOrReadOnly
from .pagination import ProductPagination


class ProductListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsSellerOwnerOrReadOnly
    ]

    def get_queryset(self):

        queryset = Product.objects.all()

        # Visitors cannot see prescription products.
        if not self.request.user.is_authenticated:
            queryset = queryset.filter(is_prescription=False)

        # Prescription filtering requires login.
        prescription = self.request.query_params.get('is_prescription')

        if prescription is not None:

            if not self.request.user.is_authenticated:
                raise NotAuthenticated(
                    'Login is required to filter prescription products.'
                )

            if prescription.lower() in ['true', '1']:
                queryset = queryset.filter(is_prescription=True)

            elif prescription.lower() in ['false', '0']:
                queryset = queryset.filter(is_prescription=False)

            else:
                raise ValidationError({
                    'is_prescription': 'Use true or false.'
                })

        # Exact category filtering.
        category = self.request.query_params.get('category')

        if category:
            queryset = queryset.filter(category__iexact=category)

        # Exact brand filtering.
        brand = self.request.query_params.get('brand')

        if brand:
            queryset = queryset.filter(brand__iexact=brand)

        # Search by product title or brand.
        search = self.request.query_params.get('search')

        if search:
            from django.db.models import Q

            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(brand__icontains=search)
            )

        # Minimum rating.
        rating = self.request.query_params.get('rating')

        if rating:
            try:
                queryset = queryset.filter(rating__gte=float(rating))
            except ValueError:
                raise ValidationError({
                    'rating': 'Enter a valid rating number.'
                })

        # Price sorting.
        ordering = self.request.query_params.get('ordering')

        if ordering in ['price', '-price']:
            queryset = queryset.order_by(ordering)

        return queryset

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class ProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = ProductSerializer

    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsSellerOwnerOrReadOnly
    ]

    def get_queryset(self):

        queryset = Product.objects.all()

        if not self.request.user.is_authenticated:
            queryset = queryset.filter(is_prescription=False)

        return queryset
