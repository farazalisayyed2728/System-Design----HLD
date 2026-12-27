import threading
import time
from decimal import Decimal
from django.db import close_old_connections, transaction
from orders.models import Customer, Wallet


def reset_wallet():
    customer, _ = Customer.objects.get_or_create(
        email="race@example.com", defaults={"name": "Race User"}
    )
    wallet, _ = Wallet.objects.update_or_create(
        customer=customer, defaults={"balance": Decimal("500.00")}
    )
    return wallet.id


def withdraw_unsafe(wallet_id, amount, results):
    close_old_connections()
    w = Wallet.objects.get(id=wallet_id)
    if w.balance >= amount:
        time.sleep(0.05)  # simulates processing delay
        w.balance -= amount
        w.save()
        results.append("ok")
    else:
        results.append("denied")
    close_old_connections()


def withdraw_safe(wallet_id, amount, results):
    close_old_connections()
    with transaction.atomic():
        w = Wallet.objects.select_for_update().get(id=wallet_id)
        if w.balance >= amount:
            time.sleep(0.05)
            w.balance -= amount
            w.save()
            results.append("ok")
        else:
            results.append("denied")
    close_old_connections()


def run_test(label, fn):
    wallet_id = reset_wallet()
    results = []
    threads = [
        threading.Thread(target=fn, args=(wallet_id, Decimal("100.00"), results))
        for _ in range(10)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    final_balance = Wallet.objects.get(id=wallet_id).balance
    print(
        f"[{label}] ok={results.count('ok')} | denied={results.count('denied')} | final_balance={final_balance}"
    )


run_test("UNSAFE (no lock)", withdraw_unsafe)
run_test("SAFE (select_for_update)", withdraw_safe)