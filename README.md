# Student Enrollment (Flask + SQLite)

A sample four-year engineering enrollment web app with add/list screens, per-year subject catalog, SQLite persistence, tests, Jenkins CI/CD, Artifactory publishing, and optional Docker deployment. Subject lists are **illustrative**, not an official university curriculum.

## Run locally

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export SECRET_KEY='replace-with-a-random-secret'
python app.py
```

Open http://127.0.0.1:5000 . Student records persist in `data/enrollment.db` (ignored by Git). Run tests with `pytest -q`.

On Windows PowerShell: `.venv\Scripts\Activate.ps1`; set the secret with `$env:SECRET_KEY='replace-with-a-random-secret'`.

## Push to GitHub

Create an empty repository on GitHub (personal account or organization). Then, in this folder:

```bash
git init
git add .
git commit -m "Initial student enrollment app"
git branch -M main
git remote add origin https://github.com/YOUR_ORG/student-enrollment.git
git push -u origin main
```

Replace `YOUR_ORG` with your organization or username. Authenticate using Git Credential Manager or a GitHub personal access token, not your account password.

## Jenkins pipeline

1. Install Jenkins with Git, Pipeline, and Credentials support, and ensure the Jenkins agent has Python 3, `venv`, `curl`, and optionally Docker Compose.
2. New Item > Pipeline > Pipeline definition: **Pipeline script from SCM** > Git > repository URL > branch `*/main` > script path `Jenkinsfile`.
3. First run tests and archives `dist/student-enrollment-BUILD_NUMBER.tar.gz` in Jenkins.
4. To publish, configure a Jenkins username/password credential with ID `artifactory-credentials`; set pipeline environment `PUBLISH_ARTIFACTORY=true`, and edit `ARTIFACTORY_URL` and `ARTIFACTORY_REPO` to your actual JFrog Artifactory base URL and existing generic repository.
5. To deploy on the **same host as the Jenkins agent**, set `DEPLOY_LOCAL=true`, ensure Docker/Compose access and `SECRET_KEY` is provided securely in the agent environment. For a separate host, replace the deploy stage with SSH or a deployment agent on that host.

**Important:** Jenkins running inside a container cannot use host `localhost` to reach Artifactory. Use a reachable host name instead. For a real deployment, configure credentials and secret environment variables in Jenkins, and protect Docker daemon access. Do not commit secrets or the database.

## Docker (optional, when ready)

```bash
export SECRET_KEY='replace-with-a-random-secret'
docker compose up -d --build
```

Open http://127.0.0.1:5000 . The named Docker volume `enrollment-data` persists SQLite records across container rebuilds. Use `docker compose down` to stop without removing the volume. To avoid data loss, back up the volume before migration.

## Artifact design

- Jenkins build artifact: versioned `.tar.gz` source bundle.
- JFrog Artifactory: `generic-local/student-enrollment/<build-number>/student-enrollment-<build-number>.tar.gz`.
- Future container registry: build a Docker image using `Dockerfile`, tag it, and push it to a Docker repository in Artifactory after configuring a registry and credentials. A generic `.tar.gz` repository is **not** a Docker registry.

## Scope and security

Demo only: no login/authorization, editing/deleting, migrations, or production-grade email verification. Keep it on a trusted local network. Add authentication, CSRF protection, audit logging, backups, and HTTPS before exposing it publicly or storing real student personal information. The local `SECRET_KEY` fallback is for development only.
