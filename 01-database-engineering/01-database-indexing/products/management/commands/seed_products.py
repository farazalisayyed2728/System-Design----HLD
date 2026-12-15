import random

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from products.models import Product


class Command(BaseCommand):

    help = "Generate realistic e-commerce products"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count",
            type=int,
            default=100000
        )

    def handle(self, *args, **options):

        count = options["count"]

        categories = [
            "Electronics",
            "Fashion",
            "Grocery",
            "Furniture",
            "Books"
        ]

        brands = [
            "Samsung",
            "Apple",
            "Nike",
            "Adidas",
            "Sony",
            "HP",
            "Dell",
            "Lenovo"
        ]

        products = []

        batch_size = 5000

        self.stdout.write(
            f"Generating {count} products..."
        )

        for i in range(count):

            product = Product(
                name=f"Product {i + 1}",
                category=random.choice(categories),
                brand=random.choice(brands),
                price=Decimal(
                    str(round(random.uniform(100, 100000), 2))
                ),
                stock=random.randint(0, 1000)
            )

            products.append(product)

            if len(products) == batch_size:

                with transaction.atomic():
                    Product.objects.bulk_create(
                        products,
                        batch_size=batch_size
                    )

                products.clear()

                self.stdout.write(
                    f"Inserted {i + 1} products"
                )

        if products:

            with transaction.atomic():
                Product.objects.bulk_create(
                    products,
                    batch_size=batch_size
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully generated {count} products!"
            )
        )