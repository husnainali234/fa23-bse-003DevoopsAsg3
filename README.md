# FA23-BSE-003 - Assignment Submission Portal with Jenkins CI

Course: CSC418 DevOps for Cloud Computing - Assignment 3
Flask portal + pytest tests + Jenkins pipeline running on a Dockerized controller/agent.

## Project structure
| Path | Purpose |
|---|---|
| `app.py`, `templates/` | Flask Assignment Submission Portal |
| `tests/test_app.py` | Automated tests (pytest) |
| `Jenkinsfile` | 7-stage declarative pipeline |
| `make_report.py` | Builds JSON report from real test results |
| `report_receiver.py` | Local Flask receiver (port 5001), runs on host |
| `agent-image/Dockerfile` | Jenkins agent image with Python |
| `scripts/` | Docker setup scripts (PowerShell + bash) |
| `COMMANDS.md` | Every terminal command, step by step |

## Run the application
```bash
python -m venv venv
venv\Scripts\activate        # Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py                # http://localhost:5000
pytest -v
```

## Report receiver (on host, outside Docker)
```bash
python report_receiver.py    # listens on 0.0.0.0:5001
```
Start it BEFORE running the pipeline. Jenkins posts to `http://host.docker.internal:5001/report`.

## Jenkins architecture
| Component | Name |
|---|---|
| Controller container | `fa23-bse-003-jenkins-controller` (2 CPU, 2 GB, built-in executors = 0) |
| Agent container | `fa23-bse-003-jenkins-agent` (1 CPU, 1 GB) |
| Agent node / label | `fa23-bse-003-linux` |
| Pipeline job | `fa23-bse-003-assignment-pipeline` |
| Volumes | `fa23-bse-003-jenkins-home`, `fa23-bse-003-agent-workspace` |
| Network | `fa23-bse-003-jenkins-network` |

Setup: run `scripts/01-setup-controller.ps1`, create the node in the UI, then `scripts/02-build-and-run-agent.ps1 -Secret <secret>`. See `COMMANDS.md`.

## Pipeline stages
Checkout -> Environment Check -> Install Dependencies -> Test -> Generate Report -> Archive Artifacts -> Send Report.
Failed tests mark the build FAILED, but the report is still generated, archived and sent.
Trigger: SCM polling every minute.
