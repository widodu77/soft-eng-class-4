from flask import Flask, request

from routes.helpers import error
from routes.menu_routes import menu_routes
from routes.order_routes import order_routes

app = Flask(__name__, static_folder="static")
app.register_blueprint(menu_routes)
app.register_blueprint(order_routes)


@app.before_request
def log_api_call():
    if request.path.startswith("/api/"):
        print(request.method, request.path, dict(request.args),
              request.get_json(silent=True), flush=True)


@app.errorhandler(400)
def bad_request(exception):
    return error("INVALID_REQUEST", "The request body is not valid JSON.", 400)


@app.errorhandler(415)
def wrong_media_type(exception):
    return error("UNSUPPORTED_MEDIA_TYPE", "The body must be sent as application/json.", 415)


@app.errorhandler(500)
def unexpected_error(exception):
    return error("INTERNAL_ERROR", "An internal error occurred.", 500)


@app.get("/")
def customer_page():
    return app.send_static_file("client.html")


@app.get("/restaurant")
def restaurant_page():
    return app.send_static_file("restaurant.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
