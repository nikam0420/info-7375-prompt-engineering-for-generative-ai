"""Synthetic controls for the independent CF01 verifier."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def experiment():
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        work = Path(folder)

        shutil.copytree(
            ROOT / "data/synthetic/controlled_failure",
            work / "data/synthetic/controlled_failure"
        )

        evidence = work / "evidence/failures"
        evidence.mkdir(parents=True)

        shutil.copy2(
            ROOT / "evidence/failures/join-failure.json",
            evidence / "join-failure.json"
        )

        yield work


def run_check(work, amount):

    file = work / "evidence/failures/join-failure.json"

    record = json.loads(file.read_text())
    record["observed_revenue_cents"] = amount

    file.write_text(json.dumps(record))

    process = subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / "scripts/independent_check.py")
        ],
        cwd=work,
        capture_output=True,
        text=True,
        timeout=10
    )

    output = work / "evidence/failures/independent-check.json"

    result = (
        json.loads(output.read_text())
        if output.exists() else None
    )

    return process, result


def test_correct_amount_accepted(experiment):
    process, result = run_check(experiment, 10000)
    assert process.returncode == 0
    assert result["verification_passed"] is True
    assert result["recommended_decision"] == "VERIFIED"


def test_overstatement_detected(experiment):
    process, result = run_check(experiment, 30000)
    assert process.returncode == 0
    assert result["verification_passed"] is False
    assert result["difference_cents"] == 20000


def test_understatement_detected(experiment):
    process, result = run_check(experiment, 5000)
    assert process.returncode == 0
    assert result["verification_passed"] is False
    assert result["difference_cents"] == -5000


def test_one_cent_error_detected(experiment):
    process, result = run_check(experiment, 10001)
    assert process.returncode == 0
    assert result["verification_passed"] is False
    assert result["difference_cents"] == 1


def test_changed_source_refused(experiment):
    source = (
        experiment
        / "data/synthetic/controlled_failure/orders.csv"
    )

    source.write_text(
        source.read_text().replace("10000", "20000")
    )

    process, result = run_check(experiment, 10000)

    assert process.returncode != 0
    assert "Source dataset changed" in process.stderr
    assert result is None
