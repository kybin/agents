import os
import subprocess
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPLETION_PATH = os.path.join(ROOT_DIR, "completions", "git-walk")
INSTALL_PATH = os.path.join(ROOT_DIR, "install.sh")


def run_git(cwd, *args):
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        check=True,
    )
    return result.stdout.strip()


def run_completion(cwd, words, cword=None):
    if cword is None:
        cword = len(words) - 1
    script = (
        'set -euo pipefail\n'
        'source "$1"\n'
        'shift\n'
        'COMP_CWORD="$1"\n'
        'shift\n'
        'COMP_WORDS=("$@")\n'
        '_git_walk\n'
        'if (( ${#COMPREPLY[@]} > 0 )); then\n'
        '    printf "%s\\n" "${COMPREPLY[@]}"\n'
        'fi\n'
    )
    result = subprocess.run(
        ["bash", "-c", script, "bash", COMPLETION_PATH, str(cword), *words],
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        check=True,
    )
    return result.stdout.splitlines()


class GitWalkCompletionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        run_git(self.repo, "init", "-b", "main")
        run_git(self.repo, "config", "user.name", "Test")
        run_git(self.repo, "config", "user.email", "test@example.com")
        run_git(self.repo, "commit", "--allow-empty", "-m", "init")
        run_git(self.repo, "branch", "feat/login")
        run_git(self.repo, "tag", "v1.0")
        head = run_git(self.repo, "rev-parse", "HEAD")
        run_git(self.repo, "update-ref", "refs/remotes/origin/dev", head)

    def tearDown(self):
        self.tmp.cleanup()

    def test_completes_branch_and_base_refs(self):
        expected = {"feat/login", "main", "origin/dev", "v1.0"}
        self.assertEqual(set(run_completion(self.repo, ["git-walk", ""])), expected)
        self.assertEqual(run_completion(self.repo, ["git-walk", "fe"]), ["feat/login"])
        self.assertEqual(run_completion(self.repo, ["git-walk", "--"]), ["--base", "--ssh"])
        self.assertEqual(
            set(run_completion(self.repo, ["git-walk", "--base", ""])),
            expected,
        )
        self.assertEqual(
            run_completion(self.repo, ["git-walk", "--base", "origin/"]),
            ["origin/dev"],
        )
        self.assertEqual(
            set(run_completion(self.repo, ["git-walk", "--base", "="])),
            expected,
        )
        self.assertEqual(
            run_completion(self.repo, ["git-walk", "--base", "=", "v"]),
            ["v1.0"],
        )
        self.assertEqual(
            set(run_completion(self.repo, ["git-walk", "feat/login", ""])),
            expected,
        )
        self.assertEqual(
            run_completion(self.repo, ["git-walk", "feat/login", "ma"]),
            ["main"],
        )
        self.assertEqual(
            run_completion(self.repo, ["git-walk", "feat/login", "main", ""]),
            [],
        )
        self.assertEqual(
            run_completion(self.repo, ["git-walk", "feat/login", "main", "--"]),
            [],
        )
        self.assertEqual(
            set(run_completion(self.repo, ["git-walk", "--base", "main", ""])),
            expected,
        )
        self.assertEqual(
            run_completion(
                self.repo,
                ["git-walk", "--base", "main", "feat/login", ""],
            ),
            [],
        )
        self.assertEqual(
            set(run_completion(self.repo, ["git", "walk", "feat/login", ""])),
            expected,
        )
        self.assertEqual(
            run_completion(self.repo, ["git", "walk", "feat/login", "main", ""]),
            [],
        )

    def test_no_local_refs_with_ssh(self):
        self.assertEqual(run_completion(self.repo, ["git-walk", "--ssh", ""]), [])
        self.assertEqual(
            run_completion(
                self.repo,
                ["git", "walk", "--ssh", "myserver", ":", "agents", ""],
            ),
            [],
        )
        self.assertEqual(
            run_completion(
                self.repo,
                ["git-walk", "--ssh", "myserver", ":", "agents", "--base", ""],
            ),
            [],
        )

    def test_install_completions(self):
        with tempfile.TemporaryDirectory() as home_dir:
            env = dict(os.environ, HOME=home_dir)
            subprocess.run(
                [INSTALL_PATH],
                cwd=ROOT_DIR,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                check=True,
            )
            installed = os.path.join(
                home_dir,
                ".local",
                "share",
                "bash-completion",
                "completions",
                "git-walk",
            )
            self.assertTrue(os.path.isfile(installed))
            with open(COMPLETION_PATH, encoding="utf-8") as src_file:
                expected = src_file.read()
            with open(installed, encoding="utf-8") as dest_file:
                self.assertEqual(dest_file.read(), expected)


if __name__ == "__main__":
    unittest.main()
