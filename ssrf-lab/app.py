from flask import Flask, request, jsonify
import requests as http_client
import ipaddress
import time
from urllib.parse import urlparse

app = Flask(__name__)

BLOCKED = {"127.0.0.1", "127.0.0.2", "0.0.0.0", "::1"}

def is_blocked(url):
    try:
        host = urlparse(url).hostname
        ip = ipaddress.ip_address(host)
        return str(ip) in BLOCKED
    except (ValueError, TypeError):
        return False

@app.route("/api/upload", methods=["POST"])
def upload():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "")
    if not url:
        return jsonify({"error": "MISSING_URL"}), 400

    if is_blocked(url):
        return jsonify({"error": "BLOCKED", "message": "Loopback addresses are not allowed"}), 403

    try:
        start = time.time()
        resp = http_client.get(url, timeout=10, allow_redirects=True)
        elapsed = round(time.time() - start, 2)

        content_type = resp.headers.get("Content-Type", "")
        if "application" not in content_type and resp.status_code == 200:
            return jsonify({"error": "INVALID_FILE", "status_code": resp.status_code,
                            "content_length": len(resp.content), "elapsed": elapsed}), 422

        return jsonify({"status": "uploaded", "content_length": len(resp.content),
                        "content_type": content_type, "elapsed": elapsed}), 200

    except http_client.exceptions.Timeout:
        return jsonify({"error": "TIMEOUT", "message": "Connection timed out"}), 504
    except http_client.exceptions.ConnectionError:
        return jsonify({"error": "CONNECTION_FAILED"}), 502
    except Exception as e:
        return jsonify({"error": "UNKNOWN", "message": str(e)}), 500

@app.route("/internal/metadata", methods=["GET"])
def metadata():
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return "Not Found", 404
    role = request.args.get("role", "")
    if role:
        return jsonify({
            "Code": "Success",
            "AccessKeyId": "FAKEID_LAB_PRACTICE_ONLY",
            "SecretAccessKey": "FAKESECRET_LAB_PRACTICE_ONLY_NOT_REAL",
            "Token": "FwoGZXIvYXdzEBAaDHqa0AP1...(truncated)",
            "Expiration": "2026-12-31T23:59:59Z"
        })
    return "upload-service-role\n", 200, {"Content-Type": "text/plain"}

@app.route("/internal/user-data", methods=["GET"])
def user_data():
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return "Not Found", 404
    return "#!/bin/bash\nDB_HOST=db-internal.acme.local\nDB_PASS=s3cretP@ss\nAPI_KEY=FAKE_KEY_FOR_LAB_PRACTICE_ONLY\n", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
