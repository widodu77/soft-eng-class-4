from business.common import is_id, ok, refused
from storage import data_access


def list_users():
    return ok(data_access.list_users())


def list_restaurants():
    return ok(data_access.list_restaurants())


def read_menu(restaurant_id):
    if not is_id(restaurant_id):
        return refused("INVALID_REQUEST", "The restaurant id must be a positive integer.")
    try:
        return ok(data_access.read_menu(restaurant_id))
    except KeyError:
        return refused("NOT_FOUND", "Restaurant not found.")


def update_dish(restaurant_id, dish_id, price_cents, available):
    if not is_id(dish_id):
        return refused("INVALID_REQUEST", "The dish id must be a positive integer.")
    if type(price_cents) is not int or price_cents < 0:
        return refused("INVALID_REQUEST", "The price must be a whole number of cents, 0 or more.")
    if type(available) is not bool:
        return refused("INVALID_REQUEST", "Availability must be true or false.")

    result = read_menu(restaurant_id)
    if result["status"] == "refused":
        return result
    for dish in result["data"]:
        if dish["id"] == dish_id:
            dish["price_cents"] = price_cents
            dish["available"] = available
            data_access.replace_dish(restaurant_id, dish)
            return ok(dish)
    return refused("NOT_FOUND", "Dish not found.")
