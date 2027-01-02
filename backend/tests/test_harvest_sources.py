"""One harvest machine that stops is reported while another still delivers."""
from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

import pytest

DEPLOYMENT = Path(__file__).resolve().parents[2] / "deployment"
SCRIPT = DEPLOYMENT / "harvest-sources.sh"
RELAY = DEPLOYMENT / "harvest-relay.sh"
REFRESH = DEPLOYMENT / "scheduled-refresh.sh"
HOUR = 3600

pytestmark = pytest.mark.skipif(not SCRIPT.exists(), reason="needs the repository checkout")


@pytest.fixture
def run(tmp_path: Path):
    def call(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", str(SCRIPT), *args], text=True, capture_output=True,
                              env={**os.environ, "STATE_DIR": str(tmp_path)})
    return call


def age(tmp_path: Path, name: str, hours: float) -> None:
    then = time.time() - hours * HOUR
    os.utime(tmp_path / "harvest-sources" / name, (then, then))


def test_nothing_is_said_while_every_machine_delivers(run, tmp_path: Path) -> None:
    run("seen", "j1900")
    run("seen", "mac")
    age(tmp_path, "j1900.seen", 239)
    assert run("check", "240", "j1900", "mac").stdout == ""


def test_only_the_silent_machine_is_named(run, tmp_path: Path) -> None:
    run("seen", "j1900")
    run("seen", "mac")
    age(tmp_path, "j1900.seen", 250)
    out = run("check", "240", "j1900", "mac").stdout
    assert "j1900 last finished a run 10d 10h ago" in out
    assert "machine mac" not in out


def test_it_is_repeated_weekly_and_ends_with_the_next_run(run, tmp_path: Path) -> None:
    run("seen", "j1900")
    age(tmp_path, "j1900.seen", 250)
    assert run("check", "240", "j1900").stdout
    assert run("check", "240", "j1900").stdout == ""
    age(tmp_path, "j1900.alerted", 169)
    assert run("check", "240", "j1900").stdout

    run("seen", "j1900")
    assert run("check", "240", "j1900").stdout == ""


def test_a_mail_from_before_the_last_run_holds_nothing_back(run, tmp_path: Path) -> None:
    run("seen", "j1900")
    age(tmp_path, "j1900.seen", 60)
    (tmp_path / "harvest-sources" / "j1900.alerted").touch()
    age(tmp_path, "j1900.alerted", 70)
    assert "j1900 last finished a run" in run("check", "48", "j1900").stdout


def test_a_machine_that_never_reported_gets_the_same_time(run, tmp_path: Path) -> None:
    assert run("check", "240", "new").stdout == ""
    age(tmp_path, "new.expected", 241)
    assert "new has not finished a run since it was listed" in run("check", "240", "new").stdout


@pytest.mark.parametrize("name", ["../x", "a b", "", "$(id)", "-x"])
def test_a_name_cannot_leave_the_folder(run, tmp_path: Path, name: str) -> None:
    assert run("seen", name).returncode == 2
    assert not (tmp_path / "harvest-sources").exists()
    assert "not a valid name" in run("check", "240", name).stdout


def relay(tmp_path: Path, python: str) -> subprocess.CompletedProcess[str]:
    """harvest-relay.sh as far as its check of the virtual environment."""
    tools, venv = tmp_path / "bin", tmp_path / "venv" / "bin"
    tools.mkdir()
    venv.mkdir(parents=True)
    for path, text in ((tools / "flock", "#!/bin/sh\nexit 0\n"), (venv / "python", python)):
        path.write_text(text)
        path.chmod(0o755)
    return subprocess.run(
        ["bash", str(RELAY)], text=True, capture_output=True,
        env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}", "SERVER": "nowhere.invalid",
             "WORK_DIR": str(tmp_path / "work"), "VENV": str(tmp_path / "venv"),
             "REPO_DIR": str(tmp_path / "no-repo")})


def test_a_moved_venv_is_explained_and_does_not_use_up_the_week(tmp_path: Path) -> None:
    done = relay(tmp_path, "#!/gone/venv/bin/python\n")
    assert done.returncode == 1
    assert "python3 -m venv --clear" in done.stderr
    assert not (tmp_path / "work" / "last-attempt").exists()


def test_a_working_venv_goes_on_to_the_crawl(tmp_path: Path) -> None:
    done = relay(tmp_path, "#!/bin/sh\nexit 0\n")
    assert "virtual" not in done.stderr
    assert (tmp_path / "work" / "last-attempt").exists()


def test_the_scheduled_refresh_mails_the_silent_machine(tmp_path: Path) -> None:
    project, tools, state = tmp_path / "repo", tmp_path / "bin", tmp_path / "state"
    for path in (project, tools, state / "harvest-sources"):
        path.mkdir(parents=True)
    (project / "deployment").symlink_to(DEPLOYMENT)
    (project / ".env").write_text(
        "OFFICIAL_FETCH=harvest\nOFFICIAL_HARVEST_SOURCES=j1900,mac\nTRANSLATE_AT_NIGHT=1\n")
    # docker writes down what it was asked; the newest harvest looks fine.
    for name, text in (("flock", "#!/bin/sh\nexit 0\n"),
                       ("docker", '#!/bin/sh\necho "$@" >> "$DOCKER_LOG"\n')):
        (tools / name).write_text(text)
        (tools / name).chmod(0o755)
    (state / "harvest-sources" / "j1900.seen").touch()
    (state / "harvest-sources" / "mac.seen").touch()
    age(state, "j1900.seen", 300)
    log = tmp_path / "docker.log"
    done = subprocess.run(
        ["bash", str(REFRESH), "official"], text=True, capture_output=True,
        env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}", "PROJECT_DIR": str(project),
             "STATE_DIR": str(state), "DOCKER_LOG": str(log)})
    assert done.returncode == 0, done.stderr
    mails = [x for x in log.read_text().splitlines() if "app.core.notify" in x]
    assert len(mails) == 1
    assert "harvest machine j1900 last finished a run" in mails[0]
    assert "machine mac" not in mails[0]
