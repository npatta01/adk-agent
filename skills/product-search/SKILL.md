---
name: product-search
description: Find products, retrieve item details, and compare or recommend products using the workshop catalog.
metadata:
  adk_additional_tools:
    - search_products
    - product_details
    - present_search_results
    - present_product_details
---

# Product search

Use the catalog tools the host provides through MCP. If the shopper gives you a product ID, go straight to `product_details(product_id)`.

## Find products

1. Turn the shopper’s request into a search query. Include the product type, important features, size or quantity, budget, and any relevant preferences.
2. Call `search_products(query)` and keep products that meet the requirements. If a listing leaves out a detail you need to check, look up the item before including it.
3. If you find too few matches, try different keywords and keep the same requirements. Tell the shopper how many products fit.

## Compare products

Call `product_details(product_id)` for each item you compare or recommend. Use the exact IDs from the catalog. For highly rated options, look at both the rating and the number of reviews.

Explain the differences that matter to the shopper and why you recommend a product. Base both on the catalog results. If a detail record is missing, say so and compare the items you could verify.

## Show the results

Give the product name, price with currency, and link when available. Say when the catalog leaves out information the shopper asked for.

- For a shortlist, use `present_search_results(product_ids)` if the host provides it. Pass distinct matching IDs from the latest successful search in the order they should appear. If the search returned no products, pass `[]`.
- To show one item, use `present_product_details(product_id)` if available. Look up that item’s details in the current session first.
- Use text for comparisons and to explain recommendations. Also use text when the shopper asks for it or the host has no suitable presentation tool.
