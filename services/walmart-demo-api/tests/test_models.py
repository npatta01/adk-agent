import json
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from walmart_demo.config import Settings
from walmart_demo.models import (
    ErrorEnvelope,
    OrderDetails,
    OrderItem,
    ProductDetails,
    ProductIdentifiers,
    SearchProduct,
    SearchResponse,
    ShippingAddress,
)


def make_search_product(product_id: str) -> SearchProduct:
    return SearchProduct(
        product_id=product_id,
        name=f"Demo product {product_id}",
        price=Decimal("10.00"),
        image_url=f"https://example.test/{product_id}.jpg",
    )


def test_search_response_accepts_ten_products():
    products = [make_search_product(str(i)) for i in range(10)]

    response = SearchResponse(
        query="table", count=10, cached=False, products=products
    )

    assert response.count == 10
    assert len(response.products) == 10


def test_search_response_limits_products_to_ten():
    products = [make_search_product(str(i)) for i in range(11)]
    with pytest.raises(ValidationError):
        SearchResponse(query="table", count=11, cached=False, products=products)


@pytest.mark.parametrize("count", [-1, 11])
def test_search_response_rejects_count_outside_zero_to_ten(count: int):
    with pytest.raises(ValidationError):
        SearchResponse(query="table", count=count, cached=False, products=[])


def test_product_details_exposes_clean_public_fields():
    product = ProductDetails(
        product_id="22048376",
        name="Linon Turino dining set",
        price=Decimal("713.01"),
        description="A solid wood dining set.",
        images=["https://example.test/table.jpg"],
        identifiers=ProductIdentifiers(
            sku="22048376", upc="081438237084", model="457-417M1"
        ),
        specifications={"Material": "Wood"},
        cached=False,
    )

    assert product.identifiers.upc == "081438237084"
    assert product.specifications == {"Material": "Wood"}


def test_product_models_use_exact_documented_fields_and_numeric_json_prices():
    search = make_search_product("22048376")
    detail = ProductDetails(
        product_id="22048376",
        name="Dining set",
        price=Decimal("713.01"),
        url="https://www.walmart.com/ip/22048376",
        images=[],
        category_path=["Home"],
        fulfillment={"delivery": True, "pickup": False},
        identifiers=ProductIdentifiers(sku="22048376"),
        cached=False,
    )

    assert set(SearchProduct.model_fields) == {
        "product_id", "name", "url", "image_url", "price", "currency",
        "rating", "review_count", "availability", "seller", "sponsored",
    }
    assert set(ProductDetails.model_fields) == {
        "product_id", "name", "url", "brand", "description", "price",
        "currency", "availability", "seller", "rating", "review_count",
        "images", "category_path", "identifiers", "specifications",
        "fulfillment", "cached",
    }
    assert isinstance(json.loads(search.model_dump_json())["price"], (int, float))
    assert isinstance(json.loads(detail.model_dump_json())["price"], (int, float))


def test_order_details_rejects_negative_money_and_quantities():
    with pytest.raises(ValidationError):
        OrderItem(
            product_id="22048376",
            name="Demo item",
            unit_price=Decimal("1.00"),
            quantity=0,
            subtotal=Decimal("0.00"),
        )

    with pytest.raises(ValidationError):
        OrderDetails(
            order_id="WM-DEMO-1001",
            order_date=date(2026, 1, 5),
            status="delivered",
            total=Decimal("-1.00"),
            item_count=1,
            items=[],
            shipping_address=ShippingAddress(
                name="Demo Customer",
                street="100 Teaching Way",
                city="Demo City",
                state="AR",
                postal_code="00000",
            ),
        )


def test_error_envelope_has_stable_nested_shape():
    envelope = ErrorEnvelope(error={"code": "not_found", "message": "Missing"})

    assert envelope.model_dump() == {
        "error": {"code": "not_found", "message": "Missing"}
    }


def test_settings_requires_only_brightdata_secret(monkeypatch):
    monkeypatch.delenv("DEMO_API_KEY", raising=False)
    monkeypatch.setenv("BRIGHTDATA_API_KEY", "provider-secret")

    settings = Settings.from_env()

    assert settings.brightdata_api_key == "provider-secret"
    assert not hasattr(settings, "demo_api_key")


def test_settings_reject_empty_brightdata_key(monkeypatch):
    monkeypatch.setenv("BRIGHTDATA_API_KEY", "   ")

    with pytest.raises(ValueError, match="BRIGHTDATA_API_KEY"):
        Settings.from_env()


def test_settings_load_environment_and_defaults(monkeypatch):
    monkeypatch.setenv("BRIGHTDATA_API_KEY", " provider-secret ")
    monkeypatch.setenv("GCP_PROJECT", "teaching-project")
    monkeypatch.setenv("FIRESTORE_DATABASE", "demo-db")
    monkeypatch.setenv("USE_MEMORY_STORE", "true")

    settings = Settings.from_env()

    assert settings.brightdata_api_key == "provider-secret"
    assert settings.gcp_project == "teaching-project"
    assert settings.firestore_database == "demo-db"
    assert settings.quota_limit == 1_000
    assert settings.search_dataset_id == "gd_l95fol7l1ru6rlo116"
    assert settings.product_dataset_id == "gd_l95fol7l1ru6rlo116"
    assert settings.provider_timeout_seconds == 55
    assert settings.use_memory_store is True


def test_settings_rejects_quota_above_absolute_ceiling(monkeypatch):
    monkeypatch.setenv("BRIGHTDATA_API_KEY", "provider-secret")
    monkeypatch.setenv("QUOTA_LIMIT", "1001")

    with pytest.raises(ValueError, match="QUOTA_LIMIT must not exceed 1000"):
        Settings.from_env()
