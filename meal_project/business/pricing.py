from business.common import ok, refused
from storage import data_access

promotion_active = False


def unit_price(restaurant_id, dish):
    price = dish["price_cents"]
    if promotion_active and restaurant_id == 1 and dish["id"] == 101:
        price = (price * 90 + 50) // 100  # 10% off, rounded to the nearest cent, half up
    return price


def quote_items(restaurant_id, items):
    try:
        menu = data_access.read_menu(restaurant_id)
    except KeyError:
        return refused("NOT_FOUND", "Restaurant not found.")
    dishes = {dish["id"]: dish for dish in menu}

    lines = []
    total = 0
    for item in items:
        dish = dishes.get(item["dish_id"])
        if dish is None:
            return refused("NOT_FOUND", "Dish not found.")
        if not dish["available"]:
            return refused("DISH_UNAVAILABLE", f"{dish['name']} is unavailable.")
        price = unit_price(restaurant_id, dish)
        lines.append({"dish_id": dish["id"], "name": dish["name"],
                      "quantity": item["quantity"], "unit_price_cents": price})
        total += price * item["quantity"]
    return ok({"items": lines, "total_cents": total})
