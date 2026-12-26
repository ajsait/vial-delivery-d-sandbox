import json
import os


def save_order(order, path):
    """Append one order, as returned by checkout, to path as a line of JSON.

    Only one writer at a time: simultaneous saves to the same file, notably on
    a network share, can lose orders.
    """
    line = json.dumps(order).encode("utf-8") + b"\n"
    with open(path, "ab+") as f:
        if f.seek(0, os.SEEK_END):
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":  # e.g. an interrupted save
                line = b"\n" + line
        f.write(line)
