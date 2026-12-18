"""Build reports/report.json from the real pytest JUnit XML results."""
import json
import os
import xml.etree.ElementTree as ET

XML_PATH = "reports/junit.xml"
os.makedirs("reports", exist_ok=True)

report = {
    "student": "FA23-BSE-003",
    "job": os.getenv("JOB_NAME"),
    "build_number": os.getenv("BUILD_NUMBER"),
    "agent": os.getenv("NODE_NAME"),
    "git_commit": os.getenv("GIT_COMMIT"),
    "total": 0,
    "passed": 0,
    "failed": 0,
    "status": "UNKNOWN",
    "tests": [],
}

if os.path.exists(XML_PATH):
    root = ET.parse(XML_PATH).getroot()
    for tc in root.iter("testcase"):
        bad = tc.find("failure") is not None or tc.find("error") is not None
        report["tests"].append({
            "name": f"{tc.get('classname', '')}::{tc.get('name', '')}",
            "result": "failed" if bad else "passed",
        })
    report["total"] = len(report["tests"])
    report["failed"] = sum(t["result"] == "failed" for t in report["tests"])
    report["passed"] = report["total"] - report["failed"]
    report["status"] = "FAILED" if report["failed"] else "PASSED"
else:
    report["status"] = "ERROR_NO_RESULTS"

with open("reports/report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
