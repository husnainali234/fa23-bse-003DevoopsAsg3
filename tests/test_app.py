import pytest
from app import create_app, load_submissions, validate_submission

VALID = {
    "student_name": "Husnain",
    "registration_number": "FA23-BSE-003",
    "assignment_title": "DevOps Assignment 3",
    "submission_url": "https://github.com/example/repo",
}


@pytest.fixture
def client(tmp_path):
    data_file = str(tmp_path / "submissions.json")
    app = create_app(data_file)
    app.config["TESTING"] = True
    return app.test_client(), data_file


def test_valid_submission_is_saved(client):
    c, data_file = client
    resp = c.post("/submit", data=VALID)
    assert resp.status_code in (200, 302)
    saved = load_submissions(data_file)
    assert len(saved) == 1
    assert saved[0]["registration_number"] == "FA23-BSE-003"


def test_missing_registration_number_is_rejected(client):
    c, data_file = client
    data = dict(VALID, registration_number="")
    resp = c.post("/submit", data=data)
    assert resp.status_code == 400
    assert load_submissions(data_file) == []


def test_invalid_url_is_rejected_and_not_saved(client):
    c, data_file = client
    data = dict(VALID, submission_url="not-a-url")
    resp = c.post("/submit", data=data)
    assert resp.status_code == 400
    assert load_submissions(data_file) == []


def test_saved_submissions_are_displayed(client):
    c, _ = client
    c.post("/submit", data=VALID)
    page = c.get("/")
    assert b"FA23-BSE-003" in page.data


def test_validator_reports_all_missing_fields():
    errors = validate_submission({})
    assert set(errors) == {"student_name", "registration_number",
                           "assignment_title", "submission_url"}
