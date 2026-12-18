"""Local report receiver. Run on the HOST (outside Docker): python report_receiver.py"""
import datetime
import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/report", methods=["POST"])
def receive():
    data = request.get_json(force=True)
    os.makedirs("received_reports", exist_ok=True)
    name = f"received_reports/report_{datetime.datetime.now():%Y%m%d_%H%M%S}.json"
    with open(name, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"\n=== REPORT RECEIVED -> {name} ===")
    print(json.dumps(data, indent=2), flush=True)
    return jsonify({"status": "received", "file": name}), 200


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "receiver running"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
