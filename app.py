"""Assignment Submission Portal (Flask)."""
import json
import os
import re
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, render_template, request, url_for

REQUIRED_FIELDS = ["student_name", "registration_number", "assignment_title", "submission_url"]


def is_valid_url(value):
    """Accept only http/https URLs that have a host name."""
    try:
        parsed = urlparse(value)
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and " " not in value


def validate_submission(data):
    """Return a dict of field -> error message. Empty dict means valid."""
    errors = {}
    for field in [f for f in REQUIRED_FIELDS if f != "registration_number"]:
        if not (data.get(field) or "").strip():
            errors[field] = f"{field.replace('_', ' ').title()} is required."
    url = (data.get("submission_url") or "").strip()
    if url and not is_valid_url(url):
        errors["submission_url"] = "Submission URL must be a valid http(s) URL."
    return errors


def load_submissions(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_submission(path, record):
    items = load_submissions(path)
    items.append(record)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def create_app(data_file=None):
    app = Flask(__name__)
    app.config["DATA_FILE"] = data_file or os.path.join(os.path.dirname(__file__), "submissions.json")

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html",
                               submissions=load_submissions(app.config["DATA_FILE"]),
                               errors={}, form={})

    @app.route("/submit", methods=["POST"])
    def submit():
        form = {k: (request.form.get(k) or "").strip() for k in REQUIRED_FIELDS}
        errors = validate_submission(form)
        if errors:
            return render_template("index.html",
                                   submissions=load_submissions(app.config["DATA_FILE"]),
                                   errors=errors, form=form), 400
        save_submission(app.config["DATA_FILE"], form)
        return redirect(url_for("index"))

    @app.route("/api/submissions", methods=["GET"])
    def api_list():
        return jsonify(load_submissions(app.config["DATA_FILE"]))

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=False)
