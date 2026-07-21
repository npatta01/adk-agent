"""Read-only access to deterministic demonstration orders."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import date, timedelta
from importlib import resources

from walmart_demo.errors import InvalidRequest, NotFound
from walmart_demo.models import OrderDetails, OrderSummary


class OrderService:
    """Load and serve the package's validated synthetic order fixtures."""

    def __init__(
        self,
        today_provider: Callable[[], date] | None = None,
    ) -> None:
        fixture = resources.files("walmart_demo").joinpath("fixtures/orders.json")
        with fixture.open(encoding="utf-8") as fixture_file:
            payload = json.load(fixture_file)

        orders = [OrderDetails.model_validate(record) for record in payload]
        self._validate_orders(orders)
        self._orders = sorted(orders, key=lambda order: order.order_date, reverse=True)
        self._orders_by_id = {order.order_id: order for order in self._orders}
        self._today = today_provider or date.today

    def list_orders(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[OrderSummary]:
        """Return summaries in an inclusive date range, newest first."""

        if start_date is None and end_date is None:
            end_date = self._today()
            start_date = end_date - timedelta(days=29)
        elif start_date is None or end_date is None:
            raise InvalidRequest(
                "both start_date and end_date must be provided, or both omitted"
            )

        span = (end_date - start_date).days
        if span < 0:
            raise InvalidRequest("end_date must be on or after start_date")
        if span > 366:
            raise InvalidRequest("date range must not exceed 366 days")

        return [
            OrderSummary.model_validate(order.model_dump())
            for order in self._orders
            if start_date <= order.order_date <= end_date
        ]

    def get_order(self, order_id: str) -> OrderDetails:
        """Return one order by ID or raise the public not-found error."""

        try:
            order = self._orders_by_id[order_id]
        except KeyError as exc:
            raise NotFound(f"Order {order_id!r} was not found.") from exc
        return order.model_copy(deep=True)

    @staticmethod
    def _validate_orders(orders: list[OrderDetails]) -> None:
        order_ids = [order.order_id for order in orders]
        if len(order_ids) != len(set(order_ids)):
            raise ValueError("order fixture contains duplicate order IDs")

        for order in orders:
            if order.total != sum(item.subtotal for item in order.items):
                raise ValueError(f"order {order.order_id} total does not match its items")
            if order.item_count != sum(item.quantity for item in order.items):
                raise ValueError(
                    f"order {order.order_id} item_count does not match its quantities"
                )
            for item in order.items:
                if item.subtotal != item.unit_price * item.quantity:
                    raise ValueError(
                        f"order {order.order_id} contains an invalid line subtotal"
                    )
