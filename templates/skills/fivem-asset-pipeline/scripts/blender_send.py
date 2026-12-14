"""Run Python inside an open Blender through the BlenderMCP add-on socket (localhost:9876).

Usage: python blender_send.py script.py
Split a long script with lines starting with "#%% name"; the header before the first marker is prepended to every stage.
"""
import json
import socket
import sys
import time


def send(code, port=9876, timeout=120):
    s = socket.create_connection(("127.0.0.1", port), 10)
    s.settimeout(timeout)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf = b""
    while True:
        chunk = s.recv(65536)
        if not chunk:
            return None
        buf += chunk
        try:
            return json.loads(buf)
        except ValueError:
            pass


if __name__ == "__main__":
    text = open(sys.argv[1], encoding="utf-8").read()
    head, *stages = text.split("#%% ")
    for stage in stages or [""]:
        result = send(head + "\n#" + stage)
        print((stage.splitlines() or ["script"])[0], "->", json.dumps(result)[:600])
        if not result or result.get("status") != "success":
            sys.exit(1)
        time.sleep(1.2)
