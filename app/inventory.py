"""Simple stock management. A stock is a dict mapping item name -> quantity."""


def _check_qty(qty):
    if qty <= 0:
        raise ValueError(f"quantity must be positive, got {qty}")


def add_stock(stock, item, qty):
    """Add qty of item to the stock and return the updated stock."""
    _check_qty(qty)
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove qty of item from the stock and return the updated stock.

    Raises ValueError if more is requested than is held (an unknown item holds 0).
    """
    _check_qty(qty)
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"cannot remove {qty} of {item!r}: only {held} in stock")
    stock[item] = held - qty
    return stock


def low_stock(stock, threshold):
    """Return a sorted list of items whose quantity is below the threshold."""
    return sorted(item for item, qty in stock.items() if qty < threshold)
