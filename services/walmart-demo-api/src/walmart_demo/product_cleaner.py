"""Convert noisy Bright Data Walmart records into stable public models."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from typing import Any, Iterable, Mapping

from pydantic import ValidationError

from .errors import ProviderFailure
from .models import ProductDetails, ProductIdentifiers, SearchProduct, SearchResponse


SEARCH_ALIASES = {
    "product_id": ("us_item_id", "sku", "product_id"),
    "name": ("name", "product_name", "title"),
    "price": ("price", "final_price"),
    "rating": ("average_rating", "rating"),
    "review_count": ("number_of_reviews", "review_count", "reviews_count"),
}

_BLOCK_TAGS = {
    "br",
    "div",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "li",
    "ol",
    "p",
    "table",
    "td",
    "th",
    "tr",
    "ul",
}


class _PlainTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._ignored_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        del attrs
        if tag in {"script", "style"}:
            self._ignored_depth += 1
        elif tag in _BLOCK_TAGS:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._ignored_depth:
            self._ignored_depth -= 1
        elif tag in _BLOCK_TAGS:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self._ignored_depth:
            self.parts.append(data)


def normalize_query(query: str) -> str:
    """Return the canonical cache/search form of a query."""

    return " ".join(query.casefold().split())


def _first(record: Mapping[str, Any], aliases: Iterable[str]) -> Any:
    for alias in aliases:
        value = record.get(alias)
        if value is not None:
            return value
    return None


def _decimal(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        value = value.strip().replace(",", "")
        if value.startswith("$"):
            value = value[1:]
    try:
        return float(Decimal(str(value)))
    except (InvalidOperation, ValueError):
        return None


def _float(value: Any) -> float | None:
    try:
        return None if value is None or value == "" else float(value)
    except (TypeError, ValueError):
        return None


def _integer(value: Any) -> int | None:
    if isinstance(value, str):
        value = value.replace(",", "").strip()
    try:
        return None if value is None or value == "" else int(value)
    except (TypeError, ValueError):
        return None


def _plain_text(value: Any) -> str | None:
    if value is None:
        return None
    parser = _PlainTextParser()
    parser.feed(str(value))
    parser.close()
    text = " ".join("".join(parser.parts).split())
    return text or None


def _specification_map(value: Any) -> dict[str, str]:
    if isinstance(value, Mapping):
        return {
            str(name): str(spec_value)
            for name, spec_value in value.items()
            if name is not None and spec_value is not None
        }
    if not isinstance(value, list):
        return {}

    specifications: dict[str, str] = {}
    for item in value:
        if not isinstance(item, Mapping):
            continue
        name = item.get("name")
        spec_value = item.get("value")
        if name is not None and spec_value is not None:
            specifications[str(name)] = str(spec_value)
    return specifications


def _record_id(record: Mapping[str, Any]) -> str | None:
    value = _first(record, SEARCH_ALIASES["product_id"])
    if value is None and isinstance(record.get("product_identifiers"), Mapping):
        value = _first(record["product_identifiers"], ("us_item_id", "id"))
    return None if value is None else str(value)


def _provider_model(model_type: type, **values: Any) -> Any:
    try:
        return model_type(**values)
    except ValidationError as exc:
        raise ProviderFailure() from exc


def clean_search(payload: list[dict], query: str, cached: bool) -> SearchResponse:
    """Clean at most ten usable Walmart search records."""

    products: list[SearchProduct] = []
    for record in payload:
        if not isinstance(record, Mapping):
            continue
        product_id = _record_id(record)
        name = _first(record, SEARCH_ALIASES["name"])
        if product_id is None or name is None:
            continue
        products.append(
            _provider_model(
                SearchProduct,
                product_id=product_id,
                name=str(name),
                price=_decimal(_first(record, SEARCH_ALIASES["price"])),
                currency=str(record.get("currency") or "USD"),
                image_url=_first(record, ("image_url", "main_image")),
                url=_first(record, ("url", "product_url")),
                rating=_float(_first(record, SEARCH_ALIASES["rating"])),
                review_count=_integer(_first(record, SEARCH_ALIASES["review_count"])),
                availability=_first(
                    record, ("availability", "availability_text")
                ),
                seller=_first(record, ("seller", "seller_name")),
                sponsored=bool(record.get("sponsored", False)),
            )
        )
        if len(products) == 10:
            break

    return SearchResponse(
        query=normalize_query(query),
        count=len(products),
        cached=cached,
        products=products,
    )


def _select_product(payload: list[dict] | dict, product_id: str) -> Mapping[str, Any]:
    if isinstance(payload, Mapping):
        if payload and _record_id(payload) == product_id:
            return payload
        raise ProviderFailure()
    if not payload:
        raise ProviderFailure()
    for record in payload:
        if isinstance(record, Mapping) and _record_id(record) == product_id:
            return record
    raise ProviderFailure()


def _category_path(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    result: list[str] = []
    for item in value:
        if isinstance(item, str) and item:
            result.append(item)
        elif isinstance(item, Mapping):
            name = item.get("name") or item.get("title")
            if name:
                result.append(str(name))
    return result


def clean_product(
    payload: list[dict] | dict, product_id: str, cached: bool
) -> ProductDetails:
    """Clean one Walmart PDP record, excluding provider-only metadata."""

    record = _select_product(payload, product_id)
    name = _first(record, SEARCH_ALIASES["name"])
    if name is None or not str(name).strip():
        raise ProviderFailure()
    nested = record.get("product_identifiers")
    identifiers = nested if isinstance(nested, Mapping) else {}
    specifications = _specification_map(record.get("specifications"))

    sku = _first(record, ("sku", "us_item_id", "product_id")) or _first(
        identifiers, ("us_item_id", "id")
    )
    upc = _first(record, ("upc",)) or _first(identifiers, ("upc",))
    model = _first(record, ("model", "mpn")) or _first(identifiers, ("model",))
    if model is None:
        model = specifications.get("Model")
    gtin = _first(record, ("gtin",)) or _first(identifiers, ("gtin",))

    images = record.get("images", record.get("image_urls"))
    if not isinstance(images, list):
        main_image = record.get("main_image")
        images = [main_image] if main_image else []

    fulfillment = record.get("fulfillment")
    if not isinstance(fulfillment, Mapping):
        fulfillment = {}

    category_path = _category_path(record.get("category_path"))
    if not category_path:
        category_path = _category_path(record.get("breadcrumbs"))

    delivery = fulfillment.get("delivery")
    if delivery is None:
        delivery = record.get("available_for_delivery", False)
    pickup = fulfillment.get("pickup")
    if pickup is None:
        pickup = record.get("available_for_pickup", False)

    return _provider_model(
        ProductDetails,
        product_id=product_id,
        name=str(name),
        url=_first(record, ("url", "product_url")),
        price=_decimal(_first(record, SEARCH_ALIASES["price"])),
        currency=str(record.get("currency") or "USD"),
        availability=_first(record, ("availability", "availability_text")),
        seller=_first(record, ("seller", "seller_name")),
        brand=record.get("brand"),
        description=_plain_text(_first(record, ("description", "short_description"))),
        images=[str(url) for url in images if url],
        category_path=category_path,
        rating=_float(_first(record, SEARCH_ALIASES["rating"])),
        review_count=_integer(_first(record, SEARCH_ALIASES["review_count"])),
        identifiers=ProductIdentifiers(
            sku=str(sku or product_id),
            upc=None if upc is None else str(upc),
            model=None if model is None else str(model),
            gtin=None if gtin is None else str(gtin),
        ),
        specifications=specifications,
        fulfillment={
            "delivery": bool(delivery),
            "pickup": bool(pickup),
        },
        cached=cached,
    )
