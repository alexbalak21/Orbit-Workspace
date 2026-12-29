from flask import request
from errors import AppError

def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict): raise AppError("Send a JSON object.")
    return data
