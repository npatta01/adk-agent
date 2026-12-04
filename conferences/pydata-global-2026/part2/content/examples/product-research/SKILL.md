---
name: product-research
description: Find and compare products from catalog evidence.
metadata:
  adk_additional_tools:
    - search_products
    - product_details
---

# Procedure

1. Put the user's constraints into one search query.
2. Keep only matching candidates and their returned IDs.
3. When asked to compare, fetch each candidate's full details.
4. Use returned fields; state what is missing.

## Grounding

- Consider both rating and review count when the user asks for highly rated products.
- Use only IDs returned by search when calling product_details.
- Report errors or too few candidates plainly; never invent missing facts or IDs.
