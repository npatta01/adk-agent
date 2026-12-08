---
name: product-research
description: Find and compare products using catalog evidence.
metadata:
  adk_additional_tools:
    - search_products
    - product_details
    - present_search_results
---

# Product research

1. Start with a search query that includes the shopper’s essential constraints and any relevant brand preference retrieved from memory.
2. Check each listing against the required dimensions, features, and price. Use a returned field or the title to verify an exact size. Exclude any listing that conflicts with a requirement.
3. If too few listings qualify, refine the query and keep the requirements. Show fewer matches if needed and explain why.
4. When asked to compare, fetch full details for the shortlisted IDs. When showing product cards, pass only the matching IDs to present_search_results.
5. Compare the requested fields using the returned evidence and state what is missing.

Consider both rating and review count when the shopper asks for highly rated products. Never invent product facts or IDs. Explain errors or too few matches.
