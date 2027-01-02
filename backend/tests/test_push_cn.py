"""deployment/push-cn.sh against a fake server: ssh and scp run on this machine.

What matters: the release on the server ends up as the commit, keeps its
.env.cn, and is not touched until the whole upload has arrived.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "deployment" / "push-cn.sh"

pytestmark = pytest.mark.skipif(
    not (SCRIPT.exists() and shutil.which("rsync") and shutil.which("git")),
    reason="needs the repository checkout, git and rsync")

#: Drops the options and the host, then runs the command in the server's home.
FAKE_SSH = """#!/usr/bin/env bash
while [[ "$1" == -* ]]; do
  case "$1" in -p|-i|-o|-l) shift 2 ;; *) shift ;; esac
done
shift
if [[ "$*" == rsync* && -f "$FAKE_STATE/drop" ]]; then
  rm "$FAKE_STATE/drop"
  exit 255
fi
cd "$FAKE_HOME"
export HOME="$FAKE_HOME"
if [[ -n "${FAKE_NO_RSYNC:-}" ]]; then
  # Everything but rsync, wherever it is installed.
  export PATH="$FAKE_STATE/bin-without-rsync"
fi
exec bash -c "$*"
"""
FAKE_SCP = """#!/usr/bin/env bash
args=("$@")
cp "${args[$#-2]}" "$FAKE_HOME/${args[$#-1]#*:}"
"""


class Server:
    def __init__(self, tmp: Path) -> None:
        self.repo, self.app, self.home, self.state = (
            tmp / "repo", tmp / "app", tmp / "home", tmp / "state")
        for path in (self.repo, self.app, self.home, self.state, tmp / "bin"):
            path.mkdir()
        for name, text in (("ssh", FAKE_SSH), ("scp", FAKE_SCP)):
            (tmp / "bin" / name).write_text(text)
            (tmp / "bin" / name).chmod(0o755)
        (self.app / ".env.cn").write_text("SECRET=1\n")
        (self.app / "removed.txt").write_text("from an older commit\n")
        self.bin = tmp / "bin"
        self.git("init", "-q")
        (self.repo / "deployment").mkdir()
        self.write("deployment/deploy-cn.sh",
                   '#!/usr/bin/env bash\necho "$2" > "$PROJECT_DIR/../deployed"\n')
        self.write("same.txt", "unchanged\n" * 2000)
        self.write("page.txt", "one\n")
        self.sha = self.commit()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=self.repo, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, name: str, text: str) -> None:
        (self.repo / name).write_text(text)

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")
        return self.git("rev-parse", "HEAD")

    def push(self, sha: str | None = None, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT), sha or self.sha], cwd=self.repo, text=True,
            capture_output=True, timeout=60,
            env={**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}",
                 "CN_DEPLOY_HOST": "cn.example", "CN_DEPLOY_USER": "deploy",
                 "CN_DEPLOY_PORT": "", "SSH_KEY_FILE": "/dev/null",
                 "CN_APP_DIR": str(self.app), "CN_UPLOAD_RETRY_SECONDS": "0",
                 "FAKE_HOME": str(self.home), "FAKE_STATE": str(self.state), **env})

    def assert_released(self) -> None:
        assert (self.app / "page.txt").read_text() == (self.repo / "page.txt").read_text()
        assert (self.app / "same.txt").exists()
        assert not (self.app / "removed.txt").exists()
        assert not (self.app / ".git").exists()
        assert (self.app / ".env.cn").read_text() == "SECRET=1\n"
        assert (self.app.parent / "deployed").read_text().strip() == self.sha
        assert not (self.home / ".cache" / "monash-hub-cn-stage").exists()


@pytest.fixture
def server(tmp_path: Path) -> Server:
    return Server(tmp_path)


def sent(output: str) -> int:
    line = next(x for x in output.splitlines() if x.startswith("Total transferred file size"))
    return int("".join(c for c in line if c.isdigit()))


def test_only_changed_files_are_sent(server: Server) -> None:
    first = server.push()
    assert first.returncode == 0, first.stderr
    server.assert_released()

    server.write("page.txt", "two\n")
    server.sha = server.commit()
    second = server.push()
    assert second.returncode == 0, second.stderr
    server.assert_released()
    assert sent(second.stdout) == len("two\n")


def test_a_dropped_upload_is_tried_again(server: Server) -> None:
    (server.state / "drop").touch()
    done = server.push()
    assert done.returncode == 0, done.stderr
    assert "attempt 1 of 4 failed" in done.stderr
    server.assert_released()


def test_the_release_is_untouched_when_the_upload_never_arrives(server: Server) -> None:
    (server.state / "drop").touch()
    done = server.push(CN_UPLOAD_ATTEMPTS="1")
    assert done.returncode != 0
    assert (server.app / "removed.txt").exists()
    assert not (server.app.parent / "deployed").exists()


def test_a_server_without_rsync_gets_the_archive(server: Server) -> None:
    tools = server.state / "bin-without-rsync"
    tools.mkdir()
    for name in ("bash", "mkdir", "rm", "tar", "gzip", "find", "cp", "chmod", "cat", "env"):
        (tools / name).symlink_to(shutil.which(name) or name)
    done = server.push(FAKE_NO_RSYNC="1")
    assert done.returncode == 0, done.stderr
    assert "(archive)" in done.stdout
    server.assert_released()


def test_a_missing_env_file_stops_it(server: Server) -> None:
    (server.app / ".env.cn").unlink()
    done = server.push(CN_UPLOAD_ATTEMPTS="1")
    assert done.returncode != 0
    assert ".env.cn is missing" in done.stderr
    assert (server.app / "removed.txt").exists()


@pytest.mark.parametrize("sha", ["main", "0" * 40, "abc; rm -rf /"])
def test_only_the_checked_out_commit_is_accepted(server: Server, sha: str) -> None:
    assert server.push(sha).returncode != 0
    assert not (server.app.parent / "deployed").exists()
