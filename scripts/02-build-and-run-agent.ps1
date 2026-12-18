# Usage: .\scripts\02-build-and-run-agent.ps1 -Secret <NODE_SECRET>
param([Parameter(Mandatory=$true)][string]$Secret)

docker build -t fa23-bse-003-jenkins-agent-image .\agent-image

docker run -d `
  --name fa23-bse-003-jenkins-agent `
  --network fa23-bse-003-jenkins-network `
  --cpus="1" --memory="1g" `
  --add-host=host.docker.internal:host-gateway `
  -v fa23-bse-003-agent-workspace:/home/jenkins/agent `
  -e JENKINS_URL=http://fa23-bse-003-jenkins-controller:8080 `
  -e JENKINS_AGENT_NAME=fa23-bse-003-linux `
  -e JENKINS_SECRET=$Secret `
  -e JENKINS_AGENT_WORKDIR=/home/jenkins/agent `
  -e JENKINS_WEB_SOCKET=true `
  fa23-bse-003-jenkins-agent-image

docker ps
