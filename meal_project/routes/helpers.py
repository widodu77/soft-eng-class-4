from flask import abort, jsonify, request

STATUS_CODES = {"INVALID_REQUEST": 400, "NOT_FOUND": 404, "DISH_UNAVAILABLE": 409}


def error(code, message, status):
    return jsonify(error={"code": code, "message": message}), status


def refusal(result):
    return error(result["reason"], result["message"], STATUS_CODES[result["reason"]])


def to_int(text):
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def read_body():
    body = request.get_json()
    if type(body) is not dict:
        abort(400)
    return body
