---
name: product-search
description: Use when helping a shopper find or compare products in the catalog.
metadata:
  adk_additional_tools:
    - search_products
    - product_details
---

# Product search

1. Call `search_products` with a concise query that includes the shopper’s requirements, such as “55-inch 4K TV under $400”.
2. Shortlist products that meet those requirements. If a required field is missing, check the details before treating the product as a match.
3. For a comparison or a detail lookup, call `product_details` with the exact product ID returned by search.
4. Report the product names, prices, and relevant differences supported by the catalog. State when information is missing, a tool fails, or there are fewer matches than requested.
