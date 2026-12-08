
import json
from urllib import request
from urllib.error import HTTPError, URLError

BASE_URL = "https://example.invalid"
BEARER_TOKEN = "PLACEHOLDER_TOKEN"

def _send(method, endpoint, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json",
               "Authorization": f"Bearer {BEARER_TOKEN}"}
    req = request.Request(BASE_URL + endpoint, data=data, headers=headers, method=method)
    try:
        with request.urlopen(req, timeout=10) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body) if body else None
    except HTTPError as exc:
        return exc.code, None
    except URLError as exc:
        return None, str(exc.reason)

def get_learner(learner_id):
    return _send("GET", f"/api/learner/{learner_id}")

def post_learner(payload):
    return _send("POST", "/api/learner", payload)

def put_learner(learner_id, payload):
    return _send("PUT", f"/api/learner/{learner_id}", payload)

def delete_learner(learner_id):
    return _send("DELETE", f"/api/learner/{learner_id}")
