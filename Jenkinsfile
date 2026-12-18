pipeline {
    agent { label 'fa23-bse-003-linux' }

    triggers {
        pollSCM('* * * * *')   // SCM polling every minute
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty="Commit: %H | %s"'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name:     ${env.JOB_NAME}"
                echo "Build number: ${env.BUILD_NUMBER}"
                echo "Agent name:   ${env.NODE_NAME}"
                sh 'python3 --version && hostname && pwd'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // Marks the build FAILED on test failure but lets later stages still run
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        . venv/bin/activate
                        mkdir -p reports
                        pytest -v --junitxml=reports/junit.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . venv/bin/activate
                    python make_report.py
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    curl -sS -X POST -H "Content-Type: application/json" \
                         --data @reports/report.json \
                         http://host.docker.internal:5001/report
                '''
            }
        }
    }
}
