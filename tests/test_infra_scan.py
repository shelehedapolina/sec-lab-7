import json
import subprocess
import sys


def run_hadolint():
    with open("Dockerfile", "rb") as f:
        proc = subprocess.run(
            ["docker", "run", "--rm", "-i", "hadolint/hadolint", "hadolint", "-f", "json", "-"],
            stdin=f,
            capture_output=True,
            text=True,
        )
    return json.loads(proc.stdout or "[]")


def run_checkov(target, framework):
    proc = subprocess.run(
        ["checkov", "-f", target, "--framework", framework, "-o", "json"],
        capture_output=True,
        text=True,
    )
    return json.loads(proc.stdout)


def test_dockerfile_has_no_warning_or_higher_hadolint_findings():
    findings = run_hadolint()
    blocking = [f for f in findings if f["level"] in ("warning", "error")]
    assert blocking == [], f"Dockerfile has unresolved hadolint findings: {blocking}"


def test_dockerfile_has_no_failed_checkov_checks():
    report = run_checkov("Dockerfile", "dockerfile")
    failed = report["results"]["failed_checks"]
    assert failed == [], f"Dockerfile has unresolved checkov findings: {[c['check_id'] for c in failed]}"


def test_ci_workflow_has_no_failed_checkov_checks():
    report = run_checkov(".github/workflows/security.yml", "github_actions")
    failed = report["results"]["failed_checks"]
    assert failed == [], f"CI workflow has unresolved checkov findings: {[c['check_id'] for c in failed]}"


if __name__ == "__main__":
    sys.exit(subprocess.run(["pytest", "-v", __file__]).returncode)
