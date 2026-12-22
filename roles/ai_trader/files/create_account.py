"""Create one AI-Trader account from {"name", "password"} on stdin, unless its login already works."""
import json
import sys
import urllib.error
import urllib.request

account = json.load(sys.stdin)


def post(path):
    request = urllib.request.Request(
        "http://127.0.0.1:8000/api/claw/agents/" + path,
        data=json.dumps(account).encode(),
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(request, timeout=30)


try:
    post("login")
    print("exists")
except urllib.error.HTTPError as error:
    if error.code != 401:
        raise
    post("selfRegister")
    print("created")
