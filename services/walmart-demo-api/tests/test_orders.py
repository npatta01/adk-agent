from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from walmart_demo.errors import InvalidRequest, NotFound
from walmart_demo.models import OrderDetails, OrderSummary
from walmart_demo.order_service import OrderService


EXPECTED_PRODUCT_SNAPSHOTS = {
    "15556052": (
        Decimal("3.47"),
        "https://i5.walmartimages.com/seo/Silk-Dairy-Free-Gluten-Free-Unsweet-Almond-Milk-64-fl-oz-Half-Gallon_6c322d6d-3ea5-4fa4-8c4b-19e0cb2501d4.118cc3d8cbd4405c2303dc747f3e1a90.jpeg",
    ),
    "44390948": (
        Decimal("0.98"),
        "https://i5.walmartimages.com/seo/Fresh-Banana-Each_5939a6fa-a0d6-431c-88c6-b4f21608e4be.f7cd0cc487761d74c69b7731493c1581.jpeg",
    ),
    "19857845": (
        Decimal("6.96"),
        "https://i5.walmartimages.com/seo/FAGE-Total-All-Natural-Nonfat-Plain-Greek-Strained-Yogurt-32-oz_89174d26-022a-454b-889f-5a575ce87601.7bd8303fd4b09d6507cc6471bff8d67e.jpeg",
    ),
    "47076387": (
        Decimal("5.48"),
        "https://i5.walmartimages.com/seo/Yasso-Frozen-Greek-Yogurt-Creamy-Mint-Chocolate-Chip-Better-than-Ice-Cream-Bars-4-Count_9fe14506-627d-47c0-a8f6-d982364adebe.a61c09c892302a354ac9409343ab5ee6.jpeg",
    ),
    "20032672899": (
        Decimal("307.99"),
        "https://i5.walmartimages.com/asr/bcc245dc-8e61-417c-8a4a-97868b146061.5b4eb409f4ad345753d5313590b8b2cb.jpeg",
    ),
    "510546422": (
        Decimal("174.98"),
        "https://i5.walmartimages.com/seo/AirPods-3rd-generation-with-MagSafe-Charging-Case_6776a422-11af-4dfc-8aef-40c0b4ea71ac.c0c2f32a1eb6c72eb28582436061d4e6.jpeg",
    ),
    "5368022555": (
        Decimal("16.88"),
        "https://i5.walmartimages.com/seo/Naturium-The-Glow-Getter-Multi-Oil-Hydrating-Body-Wash-Gentle-Cleanser-16-9-oz_a23b701c-ae65-425b-a3c9-2a706d53b7f1.fd828534fc3b91e180e0e167f5057efe.jpeg",
    ),
    "14271465605": (
        Decimal("8.71"),
        "https://i5.walmartimages.com/seo/Lumineux-Performance-White-Toothpaste-for-Bright-White-Teeth-Every-Day-3-75oz_e049c505-bd7c-4577-8211-8438525ac788.013dc76ee72b7e7cc3a38d3c012124df.jpeg",
    ),
    "17927763466": (
        Decimal("184.00"),
        "https://i5.walmartimages.com/seo/Ninja-Foodi-6-in-1-8-Quart-2-Basket-Air-Fryer-with-DualZone-Technology-White_79a4c86b-1ea5-4790-84ed-80c3dd43bb55.93b2a28ee1d2c8000ad29f42519376ea.jpeg",
    ),
    "9863822633": (
        Decimal("107.00"),
        "https://i5.walmartimages.com/seo/Ninja-Nutri-Blender-Pro-with-Auto-iQ-Personal-Blender-CL401A_8a94ea98-f981-4a85-89b5-98a7e0ade342.0aa9ac6022115fe95ff6aed1c756cfec.jpeg",
    ),
}


@pytest.fixture
def order_service() -> OrderService:
    return OrderService()


def test_date_filter_is_inclusive(order_service: OrderService):
    orders = order_service.list_orders(date(2026, 7, 3), date(2026, 7, 3))

    assert [order.order_id for order in orders] == ["WM-DEMO-1001"]


def test_missing_dates_default_to_exactly_thirty_calendar_days():
    service = OrderService(today_provider=lambda: date(2026, 7, 21))

    orders = service.list_orders()

    assert [order.order_id for order in orders] == [
        "WM-DEMO-1004",
        "WM-DEMO-1003",
        "WM-DEMO-1002",
        "WM-DEMO-1001",
    ]


@pytest.mark.parametrize(
    ("start_date", "end_date"),
    [(date(2026, 6, 1), None), (None, date(2026, 6, 30))],
)
def test_only_one_missing_date_is_rejected(start_date, end_date):
    service = OrderService(today_provider=lambda: date(2026, 6, 30))

    with pytest.raises(InvalidRequest, match="both start_date and end_date"):
        service.list_orders(start_date, end_date)


def test_orders_are_newest_first(order_service: OrderService):
    orders = order_service.list_orders(date(2026, 1, 1), date(2026, 12, 31))

    assert orders == sorted(orders, key=lambda item: item.order_date, reverse=True)


def test_fixture_has_four_stable_order_ids(order_service: OrderService):
    orders = order_service.list_orders(date(2026, 1, 1), date(2026, 12, 31))

    assert all(type(order) is OrderSummary for order in orders)
    assert [order.order_id for order in orders] == [
        "WM-DEMO-1004",
        "WM-DEMO-1003",
        "WM-DEMO-1002",
        "WM-DEMO-1001",
    ]


def test_four_orders_cover_requested_teaching_categories(order_service: OrderService):
    expected_ids = {
        "WM-DEMO-1001": {"15556052", "44390948", "19857845", "47076387"},
        "WM-DEMO-1002": {"20032672899", "510546422"},
        "WM-DEMO-1003": {"5368022555", "14271465605"},
        "WM-DEMO-1004": {"17927763466", "9863822633"},
    }

    for order_id, product_ids in expected_ids.items():
        order = order_service.get_order(order_id)
        assert {item.product_id for item in order.items} == product_ids


def test_fixture_totals_equal_line_subtotals(order_service: OrderService):
    orders = order_service.list_orders(date(2026, 1, 1), date(2026, 12, 31))

    for summary in orders:
        order = order_service.get_order(summary.order_id)
        assert isinstance(order, OrderDetails)
        assert order.total == sum(item.subtotal for item in order.items)
        assert order.item_count == sum(item.quantity for item in order.items)


def test_items_reference_supplied_product_snapshots(order_service: OrderService):
    orders = order_service.list_orders(date(2026, 1, 1), date(2026, 12, 31))
    items = [
        item
        for summary in orders
        for item in order_service.get_order(summary.order_id).items
    ]

    assert {item.product_id for item in items} == set(EXPECTED_PRODUCT_SNAPSHOTS)
    for item in items:
        expected_price, expected_image = EXPECTED_PRODUCT_SNAPSHOTS[item.product_id]
        assert item.unit_price == expected_price
        assert item.image_url == expected_image
        assert item.currency == "USD"


@pytest.mark.parametrize(
    ("start_date", "end_date"),
    [
        (date(2026, 2, 1), date(2026, 1, 31)),
        (date(2025, 1, 1), date(2026, 1, 3)),
    ],
)
def test_invalid_date_spans_are_rejected(
    order_service: OrderService, start_date: date, end_date: date
):
    with pytest.raises(InvalidRequest):
        order_service.list_orders(start_date, end_date)


def test_get_unknown_order_raises_not_found(order_service: OrderService):
    with pytest.raises(NotFound):
        order_service.get_order("WM-DEMO-9999")
