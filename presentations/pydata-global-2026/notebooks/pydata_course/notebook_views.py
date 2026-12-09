"""HTML rendering for notebook presentation views."""

from base64 import b64encode
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path
from typing import Any
from uuid import uuid4

_PLACEHOLDER_IMAGE = Path(__file__).resolve().parents[1] / "assets/product-photo-placeholder.png"
_PLACEHOLDER_URL = "data:image/png;base64," + b64encode(_PLACEHOLDER_IMAGE.read_bytes()).decode("ascii")
_PLACEHOLDER_ALT = "Product photo unavailable"


STYLE = """
.shopping-view {
  --ink: #18263b;
  --muted: #4c5b70;
  --rule: #dce3eb;
  --accent: #234b83;
  box-sizing: border-box;
  max-width: 930px;
  margin: 0 auto;
  padding: 24px 26px 20px;
  color: var(--ink);
  background: #fff;
  font: 15px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif;
}
.shopping-view * { box-sizing: border-box; }
.shopping-view .view-header { margin: 0 0 16px; }
.shopping-view .kicker { margin: 0 0 5px; color: var(--accent); font-size: .92rem; font-weight: 680; }
.shopping-view .view-title {
  margin: 0;
  font-size: clamp(1.55rem, 3.8vw, 2.12rem);
  font-weight: 730;
  letter-spacing: -.036em;
  line-height: 1.16;
}
.shopping-view .subtle { color: var(--muted); font-size: .9rem; }
.shopping-view .result-count { margin: 6px 0 0; }
.shopping-view .view-note { margin: 10px 0 0; }
.shopping-view .carousel-hint { display: none; margin: 6px 0 0; }
.shopping-view .search-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.shopping-view .carousel-controls { display: flex; gap: 8px; }
.shopping-view .carousel-controls[hidden] { display: none; }
.shopping-view .carousel-controls button {
  display: grid; place-items: center; width: 44px; height: 44px; padding: 0;
  border: 1px solid #afc0d4; border-radius: 50%; background: #fff;
  color: var(--accent); font: 600 20px/1 system-ui, sans-serif; cursor: pointer;
}
.shopping-view .carousel-controls button:hover:not(:disabled) { background: #edf3fb; }
.shopping-view .carousel-controls button:disabled { border-color: var(--rule); color: #78879b; cursor: default; }
.shopping-view .product-carousel {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: calc((100% - 18px) / 2);
  align-items: stretch;
  gap: 18px;
  overflow-x: auto;
  overscroll-behavior-inline: contain;
  scroll-snap-type: inline mandatory;
  scrollbar-width: thin;
  padding-bottom: 8px;
}
.shopping-view :is(.product-carousel, a, button):focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.shopping-view .product-card {
  scroll-snap-align: start;
  min-width: 0;
  display: flex;
  flex-direction: column;
  border: 1px solid var(--rule);
  border-radius: 14px;
  overflow: hidden;
  background: #f8fafd;
}
.shopping-view .product-photo {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 8 / 5;
  object-fit: contain;
  object-position: center;
  padding: 10px;
  background: #fff;
}
.shopping-view .photo-placeholder { background: #f5f7fb; }
.shopping-view .product-body { display: flex; flex: 1; flex-direction: column; padding: 16px 18px 14px; border-top: 1px solid var(--rule); }
.shopping-view .identity { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 8px; }
.shopping-view .brand { margin: 0; font-size: 1.44rem; font-weight: 740; line-height: 1.18; letter-spacing: -.025em; }
.shopping-view .model { color: var(--muted); font-size: .84rem; font-weight: 640; }
.shopping-view .product-name { margin: 4px 0 10px; font-size: 1.02rem; font-weight: 580; line-height: 1.35; }
.shopping-view .rating { margin: 0 0 12px; color: var(--muted); font-size: .88rem; }
.shopping-view .rating strong { color: var(--ink); }
.shopping-view .star { color: #8a510e; margin-right: 4px; }
.shopping-view .product-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 5px 12px;
  margin-top: auto;
  border-top: 1px solid var(--rule);
  padding-top: 10px;
}
.shopping-view .price { font-size: 1.68rem; font-weight: 740; letter-spacing: -.035em; font-variant-numeric: tabular-nums; }
.shopping-view .listing { color: var(--accent); font-size: .88rem; font-weight: 670; text-underline-offset: 3px; }
.shopping-view .detail-panel { overflow: hidden; border: 1px solid var(--rule); border-radius: 14px; }
.shopping-view .detail-panel { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); background: #f8fafd; }
.shopping-view .detail-media { display: grid; align-items: center; background: #fff; }
.shopping-view .detail-copy { padding: 17px 20px; border-left: 1px solid var(--rule); min-width: 0; }
.shopping-view .detail-copy .product-footer { margin: 0 0 13px; border-top: 0; padding-top: 1px; }
.shopping-view .description { margin: 0 0 12px; color: var(--muted); }
.shopping-view .specs { margin: 0; }
.shopping-view .specs > div {
  display: flex; justify-content: space-between; gap: 10px; padding: 6px 0; border-top: 1px solid var(--rule);
}
.shopping-view dl.specs :is(dt, dd) { width: auto; margin: 0; padding: 0; }
.shopping-view dl.specs dt { flex: 0 1 48%; color: var(--muted); }
.shopping-view dl.specs dd { font-weight: 610; text-align: right; overflow-wrap: anywhere; }
@media (max-width: 560px) {
  .shopping-view { padding: 17px 13px 13px; }
  .shopping-view .product-carousel { grid-auto-columns: 86%; gap: 10px; }
  .shopping-view .carousel-hint { display: block; }
  .shopping-view .product-body, .shopping-view .detail-copy { padding: 12px; }
  .shopping-view .detail-panel { grid-template-columns: minmax(0, 1fr); }
  .shopping-view .detail-copy { border-left: 0; border-top: 1px solid var(--rule); }
  .shopping-view .brand { font-size: 1.28rem; }
}
"""


# Broken photos also get a placeholder in notebook viewers that strip event handlers.
STYLE += f"""
.shopping-view img.product-photo[data-fallback] {{ position: relative; }}
.shopping-view img.product-photo[data-fallback]::before {{
  content: "";
  position: absolute;
  inset: 0;
  background: #f5f7fb url("{_PLACEHOLDER_URL}") center / contain no-repeat;
}}
"""

CAROUSEL_SCRIPT = """
(() => {
  const carousel = document.getElementById("__CAROUSEL_ID__");
  if (!carousel) return;
  const controls = carousel.closest(".shopping-view").querySelector(".carousel-controls");
  const [previous, next] = controls.querySelectorAll("button");
  const cards = Array.from(carousel.children);
  const maxScroll = () => carousel.scrollWidth - carousel.clientWidth;

  function update() {
    const end = maxScroll();
    controls.hidden = carousel.clientWidth === 0 || end <= 1;
    previous.disabled = carousel.scrollLeft <= 1;
    next.disabled = carousel.scrollLeft >= end - 1;
  }

  function move(direction) {
    const end = maxScroll();
    const positions = cards.map(card => Math.min(card.offsetLeft - cards[0].offsetLeft, end));
    if (direction < 0) positions.reverse();
    const target = positions.find(position => direction * (position - carousel.scrollLeft) > 2);
    if (target !== undefined) carousel.scrollTo({ left: target });
    update();
  }

  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  carousel.addEventListener("scroll", update, { passive: true });
  new ResizeObserver(update).observe(carousel);
  update();
})();
"""


def _price(value: Any, currency: str = "USD") -> str:
    if value is None:
        return "Unreported"
    raw = str(value)
    try:
        amount = Decimal(raw.replace("$", "").replace(",", ""))
    except InvalidOperation:
        return escape(raw)
    prefix = "$" if currency == "USD" else f"{escape(currency)} "
    return f"{prefix}{amount:,.2f}"


def _rating(product: dict[str, Any]) -> str:
    rating = product.get("rating")
    if rating is None:
        return ""
    reviews = product.get("review_count", product.get("reviews"))
    if isinstance(reviews, int):
        reviews = f"{reviews:,}"
    review_label = f" · {escape(str(reviews))} reviews" if reviews is not None else ""
    return (
        '<p class="rating"><span class="star" aria-hidden="true">★</span>'
        f'<strong>{escape(str(rating))} / 5</strong>{review_label}</p>'
    )


def _photo(product: dict[str, Any], photos: dict[str, str]) -> str:
    product_id = str(product["product_id"])
    images = product.get("images") or []
    url = photos.get(product_id) or product.get("image_url") or next(iter(images), "")
    if not isinstance(url, str) or not url.startswith(("https://", "data:image/jpeg;base64,")):
        return (
            f'<img class="product-photo photo-placeholder" src="{_PLACEHOLDER_URL}" '
            f'alt="{_PLACEHOLDER_ALT}">'
        )
    model = product.get("model")
    identity = (f"{product.get('brand', '')} {model}".strip() if model else product.get("name", "Product"))
    alt = f"{identity} photograph"
    return (
        f'<img class="product-photo" src="{escape(url)}" alt="{escape(alt)}" '
        f'data-fallback="{_PLACEHOLDER_URL}" data-fallback-alt="{_PLACEHOLDER_ALT}" '
        'onerror="this.onerror=null;this.alt=this.dataset.fallbackAlt;'
        "this.classList.add('photo-placeholder');"
        'this.src=this.dataset.fallback">'
    )


def _product_text(product: dict[str, Any]) -> str:
    brand = escape(str(product.get("brand") or product.get("name") or "Product"))
    name = escape(str(product.get("name") or ""))
    model = escape(str(product.get("model") or ""))
    listing_url = product.get("url") or ""
    listing = ""
    if isinstance(listing_url, str) and listing_url.startswith("https://"):
        listing = (
            f'<a class="listing" href="{escape(listing_url)}" target="_blank" rel="noopener noreferrer" '
            f'aria-label="View listing for {brand} {model}">View listing</a>'
        )
    product_name = f'<p class="product-name">{name}</p>' if name and name != brand else ""
    return f"""
      <div class="identity"><h2 class="brand">{brand}</h2><span class="model">{model}</span></div>
      {product_name}{_rating(product)}
      <div class="product-footer">
        <strong class="price">{_price(product.get("price"), product.get("currency") or "USD")}</strong>
        {listing}
      </div>
    """


def _search_results(view: dict[str, Any], photos: dict[str, str]) -> str:
    products = view["products"]
    product_cards = "".join(
        f'<article class="product-card">{_photo(product, photos)}'
        f'<div class="product-body">{_product_text(product)}</div></article>'
        for product in products
    )
    heading = str(view["query"]).strip().rstrip(".")
    heading = heading[:1].upper() + heading[1:]
    count = f"{len(products)} {'match' if len(products) == 1 else 'matches'}"
    carousel_id = f"shopping-results-{uuid4().hex}"
    results = (
        f'<div id="{carousel_id}" class="product-carousel" role="region" '
        f'aria-label="Product search results" tabindex="0">{product_cards}</div>'
        if product_cards else '<p>No matching products.</p>'
    )
    navigation = hint = script = ""
    if len(products) > 1:
        navigation = f"""
          <div class="carousel-controls" role="group" aria-label="Browse search results" hidden>
            <button type="button" aria-controls="{carousel_id}" aria-label="Previous results" title="Previous results" disabled>
              <span aria-hidden="true">←</span>
            </button>
            <button type="button" aria-controls="{carousel_id}" aria-label="Next results" title="Next results" disabled>
              <span aria-hidden="true">→</span>
            </button>
          </div>
        """
        hint = '<p class="carousel-hint subtle">Swipe or scroll to browse.</p>'
        script = f"<script>{CAROUSEL_SCRIPT.replace('__CAROUSEL_ID__', carousel_id)}</script>"
    return f"""
      <header class="view-header">
        <p class="kicker">Search results</p>
        <h1 class="view-title">{escape(heading)}</h1>
        <div class="search-toolbar">
          <p class="subtle result-count">{count}</p>
          {navigation}
        </div>
        {hint}
      </header>
      {results}
      {script}
    """


def _product_details(view: dict[str, Any], photos: dict[str, str]) -> str:
    product = view["product"]
    description = product.get("description")
    description_html = f'<p class="description">{escape(str(description))}</p>' if description else ""
    specifications = dict(product.get("specifications") or {})
    if product.get("seller"):
        specifications["Seller"] = product["seller"]
    specifications["Availability"] = product.get("availability") or "Unreported"
    facts = "".join(
        f"<div><dt>{escape(str(field))}</dt><dd>{escape(str(value if value is not None else 'Unreported'))}</dd></div>"
        for field, value in specifications.items()
    )
    return f"""
      <header class="view-header"><h1 class="view-title">Product details</h1></header>
      <article class="detail-panel">
        <div class="detail-media">{_photo(product, photos)}</div>
        <div class="detail-copy">
          {_product_text(product)}
          {description_html}
          <dl class="specs" aria-label="Specifications">{facts}</dl>
        </div>
      </article>
    """


def render_view(view: dict[str, Any], photos: dict[str, str] | None = None, source_note: str = "") -> str:
    """Render a tool payload as HTML for use with IPython.display.HTML."""
    render = {
        "search_results": _search_results,
        "product_details": _product_details,
    }
    content = render[view["view"]](view, photos or {})
    note = f'<p class="view-note subtle">{escape(source_note)}</p>' if source_note else ""
    return f'<style>{STYLE}</style><section class="shopping-view">{content}{note}</section>'
