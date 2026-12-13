from business.common import is_id, ok, refused
from storage import data_access


def customer_orders(user_id):
    if not is_id(user_id):
        return refused("INVALID_REQUEST", "The customer id must be a positive integer.")
    if user_id not in [user["id"] for user in data_access.list_users()]:
        return refused("NOT_FOUND", "Customer not found.")
    return ok(data_access.list_orders(user_id=user_id))


def restaurant_orders(restaurant_id):
    if not is_id(restaurant_id):
        return refused("INVALID_REQUEST", "The restaurant id must be a positive integer.")
    if restaurant_id not in [place["id"] for place in data_access.list_restaurants()]:
        return refused("NOT_FOUND", "Restaurant not found.")
    return ok(data_access.list_orders(restaurant_id=restaurant_id))
