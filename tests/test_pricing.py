# tests/test_pricing.py
import pytest

from orderlab.pricing import final_total, subtotal


# --- Level 1: subtotal ---------------------------------------------------
def test_subtotal_normal():
    # Arrange
    price = 10_000
    quantity = 2
    # Act
    result = subtotal(price, quantity)
    # Assert
    assert result == 20_000


def test_subtotal_zero():
    assert subtotal(0, 3) == 0


@pytest.mark.parametrize("price, qty", [(-100, 2), (100, -1)])
def test_subtotal_negative(price, qty):
    with pytest.raises(ValueError, match="negative input"):
        subtotal(price, qty)


# --- Level 2: final_total (할인 + 배송비) ---------------------------------
@pytest.mark.parametrize(
    "price, qty, discount, expected",
    [
        (10_000, 2, 0, 23_000),  # 정상: 배송비 부과
        (49_999, 1, 0, 52_999),  # 경계: 기준 1원 미만 → 배송비
        (50_000, 1, 0, 50_000),  # 경계: 기준 충족 → 무료
        (50_001, 1, 0, 50_001),  # 경계: 기준 초과 → 무료
        (10_000, 2, 10, 21_000),  # 할인 후 배송비
        (60_000, 1, 20, 51_000),  # 할인 후에도 5만원 이상 → 무료
        (55_000, 1, 10, 52_500),  # 할인 전 5만원 이상이지만 할인 후 미만
        (10_000, 1, 100, 0),  # 100% 할인 → 0원, 배송비 없음
        (0, 3, 0, 0),  # 0원 주문 → 배송비 없음
    ],
)
def test_final_total(price, qty, discount, expected):
    assert final_total(price, qty, discount) == expected


@pytest.mark.parametrize("discount", [0, 100])
def test_discount_boundary_allowed(discount):
    final_total(10_000, 1, discount)  # 예외가 나지 않아야 함


def test_discount_below_zero():
    with pytest.raises(ValueError):
        final_total(10_000, 2, -1)


def test_discount_over_100():
    with pytest.raises(ValueError, match="invalid discount"):
        final_total(10_000, 2, 101)


def test_final_total_negative_price():
    with pytest.raises(ValueError, match="negative input"):
        final_total(-1, 1, 0)
