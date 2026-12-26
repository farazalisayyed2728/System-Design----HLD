import time
from django.db import connection
from django.test.utils import CaptureQueriesContext
from orders.models import Order


def run_benchmark(label, queryset):
    with CaptureQueriesContext(connection) as ctx:
        start = time.perf_counter()
        data = [
            {
                "id": o.id,
                "customer": o.customer.name,
                "tags": [t.name for t in o.tags.all()],
            }
            for o in queryset
        ]
        elapsed_ms = (time.perf_counter() - start) * 1000

    print(f"[{label}] rows={len(data)} | queries={len(ctx)} | time={elapsed_ms:.2f} ms")


# 1. Unoptimized (N+1 problem)
run_benchmark("UNOPTIMIZED", Order.objects.all())

# 2. Optimized (SQL JOIN for FK + separate IN query for M2M)
run_benchmark(
    "OPTIMIZED",
    Order.objects.select_related("customer").prefetch_related("tags"),
)