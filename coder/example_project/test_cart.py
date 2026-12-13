from cart import most_expensive, total


def test_total_without_discount():
    assert total([100, 50]) == 150


def test_total_with_ten_percent_off():
    assert total([100, 50], discount_percent=10) == 135


def test_most_expensive():
    assert most_expensive([3, 9, 4]) == 9
    assert most_expensive([]) is None
