def ok(data):
    return {"status": "ok", "data": data}


def refused(reason, message):
    return {"status": "refused", "reason": reason, "message": message}


def is_id(value):
    return type(value) is int and value > 0
