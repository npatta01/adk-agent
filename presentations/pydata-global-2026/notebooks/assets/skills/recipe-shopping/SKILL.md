---
name: recipe-shopping
description: Plan a dish or meal and help a shopper find the ingredients for it.
metadata:
  adk_additional_tools:
    - shop_recipe_ingredients
---

# Recipe shopping

1. Give the requested recipe with servings, ingredient amounts, and short cooking directions.
2. When the shopper wants to buy ingredients, call `shop_recipe_ingredients` once with up to three short search terms. If the shopper names which ingredients to look up, use their names and search only those items.
3. The chat displays actual catalog listings for those ingredients. Say which searches had no matches or were unavailable. Base product names, prices, and availability on the returned fields.
4. Include the cooking directions even when a catalog lookup comes back empty or is unavailable.
