#!/usr/bin/env bash
# Linux / macOS / WSL
set -e
docker network create fa23-bse-003-jenkins-network
docker volume create fa23-bse-003-jenkins-home
docker volume create fa23-bse-003-agent-workspace

docker run -d \
  --name fa23-bse-003-jenkins-controller \
  --network fa23-bse-003-jenkins-network \
  --cpus="2" --memory="2g" \
  -p 8080:8080 -p 50000:50000 \
  -v fa23-bse-003-jenkins-home:/var/jenkins_home \
  jenkins/jenkins:lts-jdk17

sleep 5
docker exec -u root fa23-bse-003-jenkins-controller mkdir -p /var/jenkins_home/init.groovy.d
docker cp jenkins-init/set-executors-zero.groovy fa23-bse-003-jenkins-controller:/var/jenkins_home/init.groovy.d/set-executors-zero.groovy
docker exec -u root fa23-bse-003-jenkins-controller chown -R jenkins:jenkins /var/jenkins_home/init.groovy.d
docker restart fa23-bse-003-jenkins-controller

echo "Waiting for Jenkins to start..."
sleep 45
echo "Initial admin password:"
docker exec fa23-bse-003-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
echo "Open http://localhost:8080"
