from flask import Flask, request, make_response, jsonify
from functools import wraps

app = Flask(__name__)

API_KEY = "xKyFakeAccessKey0123456789"
USER_ID = "user_12345"
LOCAL_PATH = "/home/user/project"
tunnel_active = True

TRUSTED_ORIGINS = {"https://dashboard.example.com", "https://app.example.com"}

def check_referer(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        referer = request.headers.get("Referer", "")
        if referer:
            from urllib.parse import urlparse
            host = urlparse(referer).netloc
            if host and not any(host == urlparse(o).netloc for o in TRUSTED_ORIGINS):
                return "This is an internal API", 400
        # BUG: if Referer is empty/absent, the check is skipped entirely
        return f(*args, **kwargs)
    return decorated

@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "https://dashboard.example.com"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response

@app.route("/", methods=["GET"])
@check_referer
def root():
    # BUG: returns executable JavaScript with credentials — any <script> tag can load this
    js = 'apiCallback("{key}", "{uid}", "{path}");'.format(
        key=API_KEY, uid=USER_ID, path=LOCAL_PATH
    )
    resp = make_response(js)
    resp.headers["Content-Type"] = "text/javascript; charset=utf-8"
    return resp

@app.route("/disconnect", methods=["GET"])
def disconnect():
    # BUG: no CSRF protection, no auth, no origin check on GET
    global tunnel_active
    tunnel_active = False
    resp = make_response('commandLineDisconnected();')
    resp.headers["Content-Type"] = "text/javascript; charset=utf-8"
    return resp

@app.route("/status", methods=["GET"])
def status():
    return jsonify({"status": tunnel_active, "token": "ba85654a-a1eb-4f54-8faf-d591c9fba454", "userId": USER_ID})

@app.route("/authorize", methods=["POST"])
def authorize():
    origin = request.headers.get("Origin", "")
    if origin not in TRUSTED_ORIGINS:
        return jsonify({"error": "forbidden"}), 403
    global tunnel_active
    tunnel_active = True
    return jsonify({"status": "authorized"})

@app.route("/reconnect", methods=["GET"])
def reconnect():
    global tunnel_active
    tunnel_active = True
    return jsonify({"status": "reconnected"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
