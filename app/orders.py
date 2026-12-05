"""Order parsing helpers used by the pipeline demo."""


def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    orders = []
    append = orders.append  # avoid an attribute lookup on every iteration
    for line in lines:
        parts = line.split(",")
        if len(parts) != 4:
            raise ValueError(f"expected 4 comma-separated values, got {len(parts)}: {line!r}")
        # int() and float() already ignore surrounding spaces; only the text field needs strip()
        append({"id": int(parts[0]), "item": parts[1].strip(),
                "qty": int(parts[2]), "price": float(parts[3])})
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
