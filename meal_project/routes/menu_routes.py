from flask import Blueprint, jsonify

from business import menu
from routes.helpers import read_body, refusal, to_int

menu_routes = Blueprint("menu_routes", __name__)


# IF-01
@menu_routes.get("/api/users")
def users():
    return jsonify(menu.list_users()["data"])


# IF-02
@menu_routes.get("/api/restaurants")
def restaurants():
    return jsonify(menu.list_restaurants()["data"])


# IF-03
@menu_routes.get("/api/restaurants/<restaurant_id>/menu")
def restaurant_menu(restaurant_id):
    result = menu.read_menu(to_int(restaurant_id))
    if result["status"] == "refused":
        return refusal(result)
    return jsonify(result["data"])


# IF-04
@menu_routes.post("/api/restaurants/<restaurant_id>/menu/<dish_id>")
def update_menu(restaurant_id, dish_id):
    body = read_body()
    result = menu.update_dish(to_int(restaurant_id), to_int(dish_id),
                              body.get("price_cents"), body.get("available"))
    if result["status"] == "refused":
        return refusal(result)
    return jsonify(ok=True)
