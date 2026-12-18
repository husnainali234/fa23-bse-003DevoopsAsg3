# All Terminal Commands (FA23-BSE-003)

Windows: use PowerShell. Replace `<username>` with your GitHub username.

## 1. Run & test the app locally
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py          # http://localhost:5000
pytest -v
```

## 2. Push to GitHub (create empty repo fa23-bse-003-assignment-portal first, PUBLIC)
```powershell
git init
git add .
git commit -m "Initial working version"
git branch -M main
git remote add origin https://github.com/<username>/fa23-bse-003-assignment-portal.git
git push -u origin main
```

## 3. Start the report receiver (host, outside Docker) - keep this terminal open
```powershell
python report_receiver.py
```

## 4. Jenkins controller
```powershell
.\scripts\01-setup-controller.ps1
```
Open http://localhost:8080 -> paste password -> install suggested plugins -> create admin user.
Verify: Manage Jenkins -> Nodes -> Built-In Node -> executors = 0 (set manually if not).

## 5. Create the agent node in Jenkins UI
Manage Jenkins -> Nodes -> New Node
- Name: fa23-bse-003-linux | Permanent Agent
- Executors: 1 | Remote root: /home/jenkins/agent
- Label: fa23-bse-003-linux | Usage: only build jobs with matching label
- Launch method: connect to controller | tick "Use WebSocket"
Copy the secret, then:
```powershell
.\scripts\02-build-and-run-agent.ps1 -Secret <PASTE_SECRET>
```

## 6. Create the pipeline job
New Item -> fa23-bse-003-assignment-pipeline -> Pipeline
- Poll SCM: `* * * * *`
- Pipeline script from SCM -> Git -> your repo URL -> branch `*/main` -> Script Path `Jenkinsfile`
Save -> Build Now.

## 7. Verification commands (screenshots)
```powershell
docker ps
docker volume ls
docker network ls
docker inspect fa23-bse-003-jenkins-controller --format "CPUs(nano)={{.HostConfig.NanoCpus}} Mem={{.HostConfig.Memory}}"
docker inspect fa23-bse-003-jenkins-agent --format "CPUs(nano)={{.HostConfig.NanoCpus}} Mem={{.HostConfig.Memory}}"
docker logs fa23-bse-003-jenkins-agent --tail 10
docker exec fa23-bse-003-jenkins-agent ls -la /home/jenkins/agent/workspace
docker exec fa23-bse-003-jenkins-agent ls /home/jenkins/agent/workspace/fa23-bse-003-assignment-pipeline
```

## 8. Agent offline -> queue -> restart demo
```powershell
docker stop fa23-bse-003-jenkins-agent
# Jenkins UI: Build Now -> screenshot Build Queue (waiting for executor)
docker start fa23-bse-003-jenkins-agent
# screenshot queued build executing
```

## 9. Resource monitoring
```powershell
docker stats --no-stream
docker stats            # live, Ctrl+C to stop
```

## 10. Task 6: pass -> fail -> fix
```powershell
# (a) passing build already pushed. Check receiver shows "failed": 0

# (b) introduce defect (see scripts/defect.patch.txt), then:
git add .
git commit -m "Introduce deliberate validation defect"
git push
# Jenkins build FAILED, receiver shows "status": "FAILED"

# (c) fix defect, then:
git add .
git commit -m "Fix validation defect"
git push
# Jenkins build SUCCESS, receiver shows updated report
```

## 11. Optional webhook instead of polling
```powershell
ngrok http 8080
```
GitHub -> Settings -> Webhooks -> `https://<ngrok-url>/github-webhook/` (application/json, push event).
Jenkins job: tick "GitHub hook trigger for GITScm polling".

## Cleanup
```powershell
docker rm -f fa23-bse-003-jenkins-agent fa23-bse-003-jenkins-controller
docker volume rm fa23-bse-003-jenkins-home fa23-bse-003-agent-workspace
docker network rm fa23-bse-003-jenkins-network
```
