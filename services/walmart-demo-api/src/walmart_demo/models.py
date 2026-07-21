"""Stable public request and response schemas."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import AliasChoices, BaseModel, Field, field_serializer


class SearchProduct(BaseModel):
    product_id: str
    name: str
    url: str | None = Field(
        default=None, validation_alias=AliasChoices("url", "product_url")
    )
    image_url: str | None = None
    price: float | None = Field(default=None, ge=0)
    currency: str = "USD"
    rating: float | None = Field(default=None, ge=0, le=5)
    review_count: int | None = Field(default=None, ge=0)
    availability: str | None = None
    seller: str | None = None
    sponsored: bool = False


class SearchResponse(BaseModel):
    query: str
    count: int = Field(ge=0, le=10)
    cached: bool
    products: list[SearchProduct] = Field(max_length=10)


class ProductIdentifiers(BaseModel):
    sku: str
    upc: str | None = None
    model: str | None = None
    gtin: str | None = None


class ProductFulfillment(BaseModel):
    delivery: bool = False
    pickup: bool = False


class ProductDetails(BaseModel):
    product_id: str
    name: str
    url: str | None = Field(
        default=None, validation_alias=AliasChoices("url", "product_url")
    )
    brand: str | None = None
    description: str | None = None
    price: float | None = Field(default=None, ge=0)
    currency: str = "USD"
    availability: str | None = None
    seller: str | None = None
    rating: float | None = Field(default=None, ge=0, le=5)
    review_count: int | None = Field(default=None, ge=0)
    images: list[str] = Field(
        default_factory=list,
        validation_alias=AliasChoices("images", "image_urls"),
    )
    category_path: list[str] = Field(default_factory=list)
    identifiers: ProductIdentifiers
    specifications: dict[str, str] = Field(default_factory=dict)
    fulfillment: ProductFulfillment = Field(default_factory=ProductFulfillment)
    cached: bool


class OrderItem(BaseModel):
    product_id: str
    name: str
    unit_price: Decimal = Field(ge=0)
    quantity: int = Field(ge=1)
    subtotal: Decimal = Field(ge=0)
    currency: str = "USD"
    image_url: str | None = None

    @field_serializer("unit_price", "subtotal", when_used="json")
    def serialize_money(self, value: Decimal) -> float:
        return float(value)


class ShippingAddress(BaseModel):
    name: str
    street: str
    city: str
    state: str
    postal_code: str
    country: str = "US"


class OrderSummary(BaseModel):
    order_id: str
    order_date: date
    status: str
    total: Decimal = Field(ge=0)
    currency: str = "USD"
    item_count: int = Field(ge=0)

    @field_serializer("total", when_used="json")
    def serialize_total(self, value: Decimal) -> float:
        return float(value)


class OrderDetails(OrderSummary):
    items: list[OrderItem]
    shipping_address: ShippingAddress


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorEnvelope(BaseModel):
    error: ErrorBody
