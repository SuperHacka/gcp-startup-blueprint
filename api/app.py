from flask import Flask
import os

app = Flask(__name__)

@app.route("/healthz/", methods=["GET"])
def healthz():
    return "server health is ok", 200

@app.route("/", methods=["GET"])
def home():
    return "hello from Cloud Run (dev)", 200


@app.route("/ping/", methods=["GET"])
def pong():
    return "Ping Pong (dev)", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
