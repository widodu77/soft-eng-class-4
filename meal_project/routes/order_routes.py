from flask import Blueprint, jsonify, request

from business import history, orders
from routes.helpers import read_body, refusal, to_int

order_routes = Blueprint("order_routes", __name__)


# IF-05
@order_routes.post("/api/orders")
def create_order():
    body = read_body()
    result = orders.place_order(body.get("user_id"), body.get("restaurant_id"),
                                body.get("items"))
    if result["status"] == "refused":
        return refusal(result)
    return jsonify(result["data"]), 201


# IF-06
@order_routes.get("/api/orders")
def customer_orders():
    result = history.customer_orders(to_int(request.args.get("user_id")))
    if result["status"] == "refused":
        return refusal(result)
    return jsonify(result["data"])


# IF-07
@order_routes.get("/api/restaurants/<restaurant_id>/orders")
def restaurant_orders(restaurant_id):
    result = history.restaurant_orders(to_int(restaurant_id))
    if result["status"] == "refused":
        return refusal(result)
    return jsonify(result["data"])
