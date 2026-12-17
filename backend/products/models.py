
from django.db import models
from django.contrib.auth.models import User


class Product(models.Model):

    PET_TYPE_CHOICES = [
        ('Dog', 'Dog'),
        ('Cat', 'Cat'),
        ('Bird', 'Bird'),
        ('Fish', 'Fish'),
        ('Small Pet', 'Small Pet'),
        ('All Pets', 'All Pets'),
    ]

    CATEGORY_CHOICES = [
        ('Dog Supplies', 'Dog Supplies'),
        ('Cat Supplies', 'Cat Supplies'),
        ('Grooming & Hygiene', 'Grooming & Hygiene'),
        ('Health & Wellness', 'Health & Wellness'),
        ('Small Pet & Bird Supplies', 'Small Pet & Bird Supplies'),
    ]

    AVAILABILITY_CHOICES = [
        ('In Stock', 'In Stock'),
        ('Out of Stock', 'Out of Stock'),
    ]

    title = models.CharField(max_length=200)

    brand = models.CharField(max_length=100)

    unit = models.CharField(max_length=100)

    pet_type = models.CharField(
        max_length=30,
        choices=PET_TYPE_CHOICES
    )

    category = models.CharField(
        max_length=100,
        choices=CATEGORY_CHOICES
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    imageUrl = models.URLField(blank=True)

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=0
    )

    total_reviews = models.PositiveIntegerField(default=0)

    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='In Stock'
    )

    description = models.TextField(blank=True)

    is_prescription = models.BooleanField(default=False)

    prescription_note = models.TextField(blank=True)

    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='products',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
