# Authored search/selection IDs; calls copied from saved Turn 2.
returned_ids = {"14566603957", "19117160038"}
selected_ids = {"14566603957", "19117160038"}
calls = [
    {"name": "get_product_details", "args": {"product_id": "14566603957"}},
    {"name": "get_product_details", "args": {"product_id": "19117160038"}},
]

detail_call_ids = {
    call["args"]["product_id"]
    for call in calls
    if call["name"] == "get_product_details"
}

assert selected_ids <= detail_call_ids
assert detail_call_ids <= returned_ids
print("PASS: selected IDs have detail calls")
