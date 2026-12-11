import importlib.machinery
import importlib.util
import os
import subprocess
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(ROOT_DIR, "bin", "git-walk")


def load_git_walk():
    loader = importlib.machinery.SourceFileLoader("git_walk", SCRIPT_PATH)
    spec = importlib.util.spec_from_loader("git_walk", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


git_walk = load_git_walk()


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


def commit_file(cwd, name, content, msg):
    with open(os.path.join(cwd, name), "w", encoding="utf-8") as f:
        f.write(content)
    run_git(cwd, "add", name)
    run_git(cwd, "commit", "-m", msg)
    return run_git(cwd, "rev-parse", "HEAD")


class GitWalkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        run_git(self.repo, "init", "-b", "main")
        run_git(self.repo, "config", "user.name", "Test")
        run_git(self.repo, "config", "user.email", "test@example.com")

    def tearDown(self):
        self.tmp.cleanup()

    def test_parse_args(self):
        default_args = git_walk.parse_args([])
        self.assertEqual(default_args.branch, "HEAD")
        self.assertEqual(default_args.base, "main")

        custom_args = git_walk.parse_args(["feat", "--base", "dev"])
        self.assertEqual(custom_args.branch, "feat")
        self.assertEqual(custom_args.base, "dev")

    def test_list_commits_from_fork_in_order(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "feat")
        first = commit_file(self.repo, "a.txt", "one\n", "first feat")
        second = commit_file(self.repo, "a.txt", "two\n", "second feat")
        run_git(self.repo, "checkout", "main")
        commit_file(self.repo, "b.txt", "main\n", "later main")

        self.assertEqual(
            git_walk.list_commits("main", "feat", cwd=self.repo),
            [first, second],
        )
        self.assertEqual(
            git_walk.list_commits("main", "main", cwd=self.repo),
            [],
        )

    def test_format_commit_and_cli_first_diff(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "feat")
        first = commit_file(self.repo, "a.txt", "one\n", "first feat")
        commit_file(self.repo, "a.txt", "two\n", "second feat")

        header, diff = git_walk.format_commit(
            first,
            0,
            2,
            color=False,
            cwd=self.repo,
        )
        self.assertTrue(header.startswith("[1/2] "))
        self.assertTrue(header.endswith(" first feat"))
        self.assertIn("-base\n+one\n", diff)
        self.assertNotIn("+two\n", diff)

        cli = subprocess.run(
            [SCRIPT_PATH, "feat"],
            cwd=self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            check=True,
        )
        self.assertTrue(cli.stdout.splitlines()[0].endswith(" first feat"))
        self.assertIn("-base\n+one\n", cli.stdout)

        empty = subprocess.run(
            [SCRIPT_PATH, "main"],
            cwd=self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            check=True,
        )
        self.assertEqual(empty.stdout, "no commits after main on main\n")


if __name__ == "__main__":
    unittest.main()
