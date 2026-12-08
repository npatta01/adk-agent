---
name: product-search
description: Find products, retrieve item details, and compare or recommend products using the workshop catalog.
metadata:
  adk_additional_tools:
    - search_products
    - product_details
---

# Product search

## Catalog operations

Use the activated `search_products(query)` and `product_details(product_id)` tools when available. The bundled [`scripts/product_catalog.py`](scripts/product_catalog.py) provides both operations over the catalog REST API.

To run the bundled script through ADK, configure `SkillToolset` with a Python execution environment or code executor that can reach the catalog. Call `run_skill_script` with `skill_name="product-search"`, `file_path="scripts/product_catalog.py"`, and the ordered arguments below. Set `query` from the shopper’s request and use the exact catalog `product_id`.

| Operation | `args` |
| --- | --- |
| Search | `["search", "--query", query]` |
| Details | `["details", "--product-id", product_id]` |

From this skill’s directory, run the same operations with Python.

```sh
python3 scripts/product_catalog.py search --query="$query"
python3 scripts/product_catalog.py details --product-id="$product_id"
```

The script uses Python’s standard library. It connects to the workshop catalog by default. Set `ORDER_API_BASE_URL` to use a different workshop catalog, including the local fixture service.

## Procedure

1. Build the query from the shopper’s product type, must-have features, size or quantity, and budget. Carry forward relevant preferences they already shared. If they ask about a known catalog ID, go straight to details.
2. Check search results against the requirements. Exclude candidates that conflict with a requirement and use details to verify any missing field that determines whether the product qualifies. For “highly rated,” weigh both the rating and review count.
3. If too few candidates qualify, refine the query with different keywords while keeping the original requirements for the shortlist. Report how many matches you found.
4. For a comparison or recommendation, fetch details for each shortlisted item using its exact returned ID. Compare the fields that matter to the shopper and explain any recommendation using the returned records.
5. Give the product name, price and currency, and product link when available. Identify any requested fields the catalog left unknown. If details return `not_found`, say that the detail record could not be found. Report catalog errors plainly.
