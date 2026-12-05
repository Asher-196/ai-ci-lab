import pytest

from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_new_item():
    assert add_stock({}, "pen", 10) == {"pen": 10}


@pytest.mark.core
def test_add_stock_existing_item():
    assert add_stock({"pen": 5}, "pen", 3) == {"pen": 8}


@pytest.mark.core
def test_remove_stock_reduces_quantity():
    assert remove_stock({"pen": 10}, "pen", 4) == {"pen": 6}


@pytest.mark.core
def test_remove_stock_too_much_raises():
    with pytest.raises(ValueError):
        remove_stock({"pen": 2}, "pen", 5)


def test_remove_stock_unknown_item_raises():
    with pytest.raises(ValueError):
        remove_stock({"pen": 2}, "book", 1)


def test_remove_exact_amount_leaves_zero():
    assert remove_stock({"pen": 3}, "pen", 3) == {"pen": 0}


def test_low_stock_lists_items_below_threshold():
    stock = {"pen": 2, "book": 10, "ink": 1}
    assert low_stock(stock, 5) == ["ink", "pen"]


def test_low_stock_empty_when_everything_is_stocked():
    assert low_stock({"pen": 10, "book": 8}, 5) == []


@pytest.mark.parametrize("qty", [0, -3])
def test_non_positive_quantity_rejected(qty):
    with pytest.raises(ValueError):
        add_stock({}, "pen", qty)
