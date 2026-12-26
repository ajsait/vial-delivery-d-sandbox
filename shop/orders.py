import json


def save_order(order, path):
    """Append one order, as returned by checkout, to path as a line of JSON."""
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(order) + "\n")
