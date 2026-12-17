
from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'brand',
        'category',
        'pet_type',
        'price',
        'availability',
        'is_prescription',
        'seller',
    )

    list_filter = (
        'category',
        'pet_type',
        'availability',
        'is_prescription',
    )

    search_fields = (
        'title',
        'brand',
    )
