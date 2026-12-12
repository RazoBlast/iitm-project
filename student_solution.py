
import hashlib
import hmac
import json
import os
import threading
import time

import labusers
import wire

PROPERTIES = dict(Integrity=True, Confidentiality=True, Authentication=True,
                  Authorization=True, Freshness=True)
USER_ACTIONS = {"student": {"move"}}
COMMANDS = {"F", "B", "L", "R", "ADMIN_RESET"}
PATH = "/car/command"
LOCK = threading.Lock()


SHARED_SECRET = os.urandom(32)
SALT = os.urandom(16)


def signing_key(password):
    verifier = hashlib.pbkdf2_hmac("sha256", password.encode(), SALT, 200_000)
    return hmac.digest(SHARED_SECRET, b"sign:" + verifier, "sha256")



STUDENT_KEY = signing_key(labusers.LAB_PASSWORDS["student"])


def mask(data, nonce):
    """One fresh, secret-derived pad per fixed-size command. XOR is reversible."""
    pad = hmac.digest(SHARED_SECRET, b"pad:" + nonce, "sha256")
    return bytes(a ^ b for a, b in zip(data, pad))


def tag(key, body):
    message = b"POST /car/command\nstudent\n" + body.encode()
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def create_request(command, user, client_state):
    password = client_state.get("password", "")
    if user != "student" or not password or command not in COMMANDS:
        return wire.new_request(path=PATH, body="{}")

    key = signing_key(password)
    with LOCK:
        sequence = client_state.get("sequence", 0) + 1
        client_state["sequence"] = sequence

    nonce = os.urandom(16)
    plaintext = command.encode().ljust(16, b"\0")
    body = json.dumps({
        "seq": sequence,
        "time": time.time_ns(),
        "nonce": nonce.hex(),
        "enc": mask(plaintext, nonce).hex(),
    })
    headers = {"X-User": user, "X-Digest": tag(key, body)}
    return wire.new_request(path=PATH, headers=headers, body=body)


def verify_request(request, server_state):
    denied = {"ok": False, "reason": "Invalid request or password"}
    if request.get("method") != "POST" or request.get("path") != PATH:
        return denied
    if wire.header(request, "X-User") != "student":
        return denied

    body = request.get("body", "")
    supplied = wire.header(request, "X-Digest") or ""
    if not isinstance(body, str) or len(body) > 512:
        return denied
    if not supplied.isascii() or not hmac.compare_digest(supplied, tag(STUDENT_KEY, body)):
        return denied

    
    try:
        data = json.loads(body)
        sequence = data["seq"]
        sent = data["time"]
        nonce = bytes.fromhex(data["nonce"])
        encrypted = bytes.fromhex(data["enc"])
        if len(nonce) != 16 or len(encrypted) != 16:
            return denied
        command = mask(encrypted, nonce).rstrip(b"\0").decode("ascii")
    except (ValueError, KeyError, TypeError):
        return denied

    if command not in COMMANDS or type(sequence) is not int or type(sent) is not int:
        return denied
    with LOCK:
        if not 0 <= time.time_ns() - sent <= 30_000_000_000:
            return {"ok": False, "reason": "Expired command"}
        if sequence <= server_state.get("last", 0):
            return {"ok": False, "reason": "Repeated or out-of-order command"}
        server_state["last"] = sequence
    return {"ok": True, "user": "student", "command": command}


def authorize(user, action, server_state):
    return action in USER_ACTIONS.get(user, set())


def maintenance_auth(request, server_state):
    
    return {"ok": False}
