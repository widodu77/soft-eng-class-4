from datetime import datetime, timezone

from business import pricing
from business.common import is_id, ok, refused
from storage import data_access


def find_problem(user_id, restaurant_id, items):
    if not is_id(user_id) or not is_id(restaurant_id):
        return "The customer and restaurant ids must be positive integers."
    if type(items) is not list or len(items) == 0:
        return "The order must contain at least one dish."
    seen = []
    for item in items:
        if type(item) is not dict or not is_id(item.get("dish_id")):
            return "Each line needs a valid dish id."
        quantity = item.get("quantity")
        if type(quantity) is not int or quantity < 1 or quantity > 99:
            return "Quantity must be between 1 and 99."
        if item["dish_id"] in seen:
            return "The same dish appears on several lines."
        seen.append(item["dish_id"])
    return None


def place_order(user_id, restaurant_id, items):
    problem = find_problem(user_id, restaurant_id, items)
    if problem:
        return refused("INVALID_REQUEST", problem)
    if user_id not in [user["id"] for user in data_access.list_users()]:
        return refused("NOT_FOUND", "Customer not found.")

    quote = pricing.quote_items(restaurant_id, items)
    if quote["status"] == "refused":
        return quote

    order_id = data_access.insert_order({
        "user_id": user_id,
        "restaurant_id": restaurant_id,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "items": quote["data"]["items"],
        "total_cents": quote["data"]["total_cents"],
    })
    return ok({"order_id": order_id})
