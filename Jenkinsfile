pipeline {
  agent any
  options { timestamps() }
  environment {
    VENV = '.venv'
    ARTIFACTORY_URL = 'http://localhost:8082/artifactory'
    ARTIFACTORY_REPO = 'generic-local'
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install and test') {
      steps { sh '''python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
''' }
    }
    stage('Package') {
      steps { sh '''mkdir -p dist
VERSION="${BUILD_NUMBER:-local}"
tar -czf "dist/student-enrollment-${VERSION}.tar.gz" app.py templates static requirements.txt
''' }
    }
    stage('Publish to Artifactory') {
      when { expression { return env.PUBLISH_ARTIFACTORY == 'true' } }
      steps {
        withCredentials([usernamePassword(credentialsId: 'artifactory-credentials', usernameVariable: 'ART_USER', passwordVariable: 'ART_PASS')]) {
          sh '''set +x
curl --fail --show-error --silent --user "$ART_USER:$ART_PASS" --upload-file "dist/student-enrollment-${BUILD_NUMBER}.tar.gz" "${ARTIFACTORY_URL}/${ARTIFACTORY_REPO}/student-enrollment/${BUILD_NUMBER}/student-enrollment-${BUILD_NUMBER}.tar.gz"
'''
        }
      }
    }
    stage('Deploy to local server') {
      when { expression { return env.DEPLOY_LOCAL == 'true' } }
      steps {
        sh '''# Jenkins agent must be on the deployment host with Docker access.
docker compose up -d --build
'''
      }
    }
  }
  post { always { archiveArtifacts artifacts: 'dist/*.tar.gz', fingerprint: true, allowEmptyArchive: true } }
}
