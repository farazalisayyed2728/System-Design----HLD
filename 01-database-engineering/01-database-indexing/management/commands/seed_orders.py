import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from orders.models import Customer, Tag, Order


class Command(BaseCommand):
    help = "Seed customers, tags, and orders for N+1 benchmark"

    def handle(self, *args, **kwargs):
        tags = [Tag.objects.get_or_create(name=f"tag_{i}")[0] for i in range(10)]
        customers = Customer.objects.bulk_create(
            [Customer(name=f"User {i}", email=f"user{i}@example.com") for i in range(100)],
            ignore_conflicts=True,
        )
        customers = list(Customer.objects.all()[:100])

        orders = Order.objects.bulk_create(
            [
                Order(
                    customer=random.choice(customers),
                    total_amount=Decimal(random.randint(100, 5000)),
                )
                for _ in range(500)
            ]
        )

        # Attach 2 random tags per order
        through_model = Order.tags.through
        relations = []
        for order in orders:
            for tag in random.sample(tags, 2):
                relations.append(through_model(order_id=order.id, tag_id=tag.id))
        through_model.objects.bulk_create(relations, batch_size=1000)

        self.stdout.write(self.style.SUCCESS("Seeded 100 customers, 10 tags, 500 orders."))