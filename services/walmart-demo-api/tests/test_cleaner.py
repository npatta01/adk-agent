import json
from pathlib import Path

import pytest

from walmart_demo.errors import ProviderFailure
from walmart_demo.product_cleaner import clean_product, clean_search, normalize_query


FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def search_payload() -> list[dict]:
    return json.loads((FIXTURES / "walmart_search.json").read_text())


@pytest.fixture
def product_payload() -> list[dict]:
    return json.loads((FIXTURES / "walmart_product.json").read_text())


def test_normalize_query_collapses_case_and_whitespace():
    assert normalize_query("  Dining   TABLE \n") == "dining table"


def test_clean_search_resolves_aliases_and_skips_null_aliases(search_payload):
    result = clean_search(search_payload, "  Dining   TABLE ", cached=True)

    assert result.query == "dining table"
    assert result.cached is True
    assert result.count == 1
    assert result.products[0].product_id == "22048376"
    assert result.products[0].name.startswith("Linon Turino")
    assert result.products[0].price == pytest.approx(713.01)
    assert result.products[0].rating == 5
    assert result.products[0].review_count == 1
    assert result.products[0].url.endswith("/22048376")
    assert result.products[0].availability == "in_stock"
    assert result.products[0].seller == "Walmart.com"
    assert result.products[0].sponsored is False


def test_clean_search_accepts_alternate_aliases():
    payload = [
        {
            "us_item_id": "one",
            "name": "First",
            "final_price": 1.25,
            "average_rating": 4.5,
            "number_of_reviews": 7,
        },
        {
            "product_id": "two",
            "title": "Second",
            "price": None,
            "rating": None,
            "reviews_count": None,
        },
    ]

    result = clean_search(payload, "test", cached=False)

    assert [product.product_id for product in result.products] == ["one", "two"]
    assert result.products[1].price is None
    assert result.products[1].rating is None
    assert result.products[1].review_count is None


def test_clean_search_returns_at_most_ten(search_payload):
    result = clean_search(search_payload * 11, "table", cached=False)

    assert result.count == 10
    assert len(result.products) == 10


def test_clean_product_returns_plain_text_and_specification_map(product_payload):
    result = clean_product(product_payload, "22048376", cached=False)

    assert result.product_id == "22048376"
    assert result.name.startswith("Linon Turino")
    assert result.price == pytest.approx(713.01)
    assert "<p>" not in result.description
    assert "solid wood" in result.description
    assert result.specifications["Material"] == "Wood"
    assert result.identifiers.sku == "22048376"
    assert result.identifiers.upc == "081438237084"
    assert result.identifiers.model == "457-417M1"
    assert result.identifiers.gtin == "081438237084"
    assert result.cached is False


def test_clean_product_accepts_a_dict_and_preserves_null_optional_fields():
    result = clean_product(
        {
            "us_item_id": "item-1",
            "title": "Minimal product",
            "final_price": None,
            "short_description": None,
            "product_identifiers": {},
            "specifications": None,
        },
        "item-1",
        cached=True,
    )

    assert result.product_id == "item-1"
    assert result.price is None
    assert result.description is None
    assert result.images == []
    assert result.specifications == {}
    assert result.identifiers.sku == "item-1"
    assert result.cached is True


def test_clean_product_maps_mismatched_payload_to_provider_failure():
    payload = [
        {
            "product_id": "different-item",
            "product_name": "A different product",
            "price": 12.34,
        }
    ]

    with pytest.raises(ProviderFailure):
        clean_product(payload, "missing-item", cached=False)


@pytest.mark.parametrize("payload", [[], {}, [{"product_id": "22048376"}]])
def test_clean_product_maps_empty_or_invalid_payload_to_provider_failure(payload):
    with pytest.raises(ProviderFailure):
        clean_product(payload, "22048376", cached=False)


def test_clean_product_returns_exact_documented_detail_metadata(product_payload):
    result = clean_product(product_payload, "22048376", cached=False)

    assert result.url.endswith("/22048376")
    assert result.images == [
        "https://i5.walmartimages.com/seo/Powell-Turino-5pc-Dining-Set.jpeg",
        "https://i5.walmartimages.com/asr/Powell-Turino-detail.jpeg",
    ]
    assert result.seller == "Walmart.com"
    assert result.category_path == ["Home", "Dining Room", "Dining Sets"]
    assert result.fulfillment.model_dump() == {"delivery": True, "pickup": False}


@pytest.mark.parametrize(
    (
        "product_id",
        "name",
        "category_path",
        "breadcrumbs",
        "available_for_delivery",
        "available_for_pickup",
        "expected_categories",
    ),
    [
        (
            "22048376",
            "Linon Turino dining set",
            "/cp/dining-room-sets/1357683",
            [
                {"name": "Home"},
                {"name": "Furniture"},
                {"name": "Kitchen & Dining Furniture"},
                {"name": "Dining Room Sets"},
            ],
            True,
            False,
            ["Home", "Furniture", "Kitchen & Dining Furniture", "Dining Room Sets"],
        ),
        (
            "10315383",
            "Great Value Drink Water",
            "/cp/gallon/4896891",
            [{"name": "Food"}, {"name": "Beverages"}, {"name": "Water"}, {"name": "Gallon"}],
            True,
            True,
            ["Food", "Beverages", "Water", "Gallon"],
        ),
        (
            "1371465950",
            "The North Face tee",
            "/cp/mens-workout-shirts/1852229",
            [{"name": "Clothing"}, {"name": "Mens Clothing"}, {"name": "Mens Workout Clothing"}, {"name": "Mens Workout Shirts"}],
            True,
            False,
            ["Clothing", "Mens Clothing", "Mens Workout Clothing", "Mens Workout Shirts"],
        ),
        (
            "1773901531",
            "Trailer Connector Kit",
            None,
            [],
            False,
            False,
            [],
        ),
        (
            "1579492084",
            "Portable infrared sauna",
            "/cp/portable-saunas/1413925",
            [{"name": "Patio & Garden"}, {"name": "Saunas"}, {"name": "Portable Saunas"}],
            False,
            False,
            ["Patio & Garden", "Saunas", "Portable Saunas"],
        ),
    ],
)
def test_clean_product_handles_all_supplied_pdp_category_and_fulfillment_shapes(
    product_id,
    name,
    category_path,
    breadcrumbs,
    available_for_delivery,
    available_for_pickup,
    expected_categories,
):
    """Representative fields are extracted from the five supplied PDP records."""

    result = clean_product(
        {
            "product_id": product_id,
            "product_name": name,
            "category_path": category_path,
            "breadcrumbs": breadcrumbs,
            "available_for_delivery": available_for_delivery,
            "available_for_pickup": available_for_pickup,
        },
        product_id,
        cached=False,
    )

    assert result.category_path == expected_categories
    assert result.fulfillment.model_dump() == {
        "delivery": available_for_delivery,
        "pickup": available_for_pickup,
    }


def test_clean_product_preserves_nested_normalized_fulfillment_and_category_shapes():
    result = clean_product(
        {
            "product_id": "123",
            "product_name": "Normalized product",
            "category_path": ["Home", {"title": "Furniture"}],
            "breadcrumbs": [{"name": "Ignored fallback"}],
            "fulfillment": {"delivery": False, "pickup": True},
            "available_for_delivery": True,
            "available_for_pickup": False,
        },
        "123",
        cached=False,
    )

    assert result.category_path == ["Home", "Furniture"]
    assert result.fulfillment.model_dump() == {"delivery": False, "pickup": True}


def test_clean_product_maps_schema_invalid_record_to_provider_failure():
    with pytest.raises(ProviderFailure):
        clean_product(
            {"product_id": "22048376", "name": "Bad price", "price": -1},
            "22048376",
            cached=False,
        )


def test_clean_search_maps_schema_invalid_record_to_provider_failure():
    with pytest.raises(ProviderFailure):
        clean_search(
            [{"product_id": "22048376", "name": "Bad rating", "rating": 9}],
            "table",
            cached=False,
        )
