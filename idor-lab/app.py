from flask import Flask, request, jsonify
from functools import wraps
import secrets

app = Flask(__name__)

USERS = {"alice": "password1", "bob": "password2"}
sessions = {}

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or USERS.get(auth.username) != auth.password:
            return jsonify({"error": "unauthorized"}), 401, {"WWW-Authenticate": "Basic realm='hub'"}
        request.user = auth.username
        return f(*args, **kwargs)
    return decorated

@app.route("/api/sessions", methods=["GET"])
@require_auth
def list_sessions():
    owned = {k: v for k, v in sessions.items() if v["owner"] == request.user}
    return jsonify({"sessions": list(owned.keys())})

@app.route("/api/session", methods=["POST"])
@require_auth
def create_session():
    sid = secrets.token_hex(20)
    sessions[sid] = {
        "owner": request.user,
        "url": request.json.get("url", "about:blank") if request.is_json else "about:blank",
        "cookies": [{"name": "session_token", "value": secrets.token_hex(8), "httpOnly": True}],
        "source": "<html><body><h1>Welcome, {}</h1><p>Secret data here</p></body></html>".format(request.user),
        "logs": [],
    }
    return jsonify({"sessionId": sid, "owner": request.user}), 201

@app.route("/api/session/<sid>", methods=["GET"])
@require_auth
def get_session(sid):
    # BUG: no ownership check — any authenticated user can read any session
    if sid not in sessions:
        return jsonify({"error": "not found"}), 404
    s = sessions[sid]
    return jsonify({"sessionId": sid, "owner": s["owner"], "url": s["url"], "cookies": s["cookies"]})

@app.route("/api/session/<sid>/source", methods=["GET"])
@require_auth
def get_source(sid):
    # BUG: no ownership check
    if sid not in sessions:
        return jsonify({"error": "not found"}), 404
    return jsonify({"value": sessions[sid]["source"]})

@app.route("/api/session/<sid>/execute", methods=["POST"])
@require_auth
def execute_js(sid):
    # BUG: no ownership check
    if sid not in sessions:
        return jsonify({"error": "not found"}), 404
    script = request.json.get("script", "") if request.is_json else ""
    sessions[sid]["logs"].append(script)
    return jsonify({"value": "executed: " + script})

@app.route("/api/session/<sid>", methods=["DELETE"])
@require_auth
def delete_session(sid):
    # BUG: no ownership check — any user can kill any session
    if sid not in sessions:
        return jsonify({"error": "not found"}), 404
    del sessions[sid]
    return jsonify({"value": "session terminated"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
