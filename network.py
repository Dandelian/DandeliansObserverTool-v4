import json

def message(id, message, notes=None):
    data = {
        'id':id,
        'message':message,
        'notes': notes # completely unused atm
    }
    return json.dumps(data).encode()