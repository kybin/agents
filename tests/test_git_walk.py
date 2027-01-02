import contextlib
import importlib.machinery
import importlib.util
import io
import os
import pty
import select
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

        pos_args = git_walk.parse_args(["feat", "dev"])
        self.assertEqual(pos_args.branch, "feat")
        self.assertEqual(pos_args.base, "dev")

        custom_args = git_walk.parse_args(["feat", "--base", "dev"])
        self.assertEqual(custom_args.branch, "feat")
        self.assertEqual(custom_args.base, "dev")

        base_only = git_walk.parse_args(["--base", "dev"])
        self.assertEqual(base_only.branch, "HEAD")
        self.assertEqual(base_only.base, "dev")

        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                git_walk.parse_args(["feat", "dev", "--base", "other"])
        self.assertEqual(ctx.exception.code, 2)

    def test_positional_base_branch_and_commit(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "dev")
        commit_file(self.repo, "dev.txt", "dev\n", "dev commit")
        run_git(self.repo, "checkout", "-b", "feat")
        first = commit_file(self.repo, "a.txt", "one\n", "first feat")
        second = commit_file(self.repo, "a.txt", "two\n", "second feat")
        third = commit_file(self.repo, "a.txt", "three\n", "third feat")

        by_branch = subprocess.run(
            [SCRIPT_PATH, "feat", "dev"],
            cwd=self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            check=True,
        )
        self.assertTrue(by_branch.stdout.splitlines()[0].startswith("[1/3] "))
        self.assertTrue(by_branch.stdout.splitlines()[0].endswith(" first feat"))

        by_commit = subprocess.run(
            [SCRIPT_PATH, "feat", first],
            cwd=self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            check=True,
        )
        self.assertTrue(by_commit.stdout.splitlines()[0].startswith("[1/2] "))
        self.assertTrue(by_commit.stdout.splitlines()[0].endswith(" second feat"))

        by_short_commits = subprocess.run(
            [SCRIPT_PATH, third[:7], second[:7]],
            cwd=self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            check=True,
        )
        self.assertTrue(
            by_short_commits.stdout.splitlines()[0].startswith("[1/1] ")
        )
        self.assertTrue(
            by_short_commits.stdout.splitlines()[0].endswith(" third feat")
        )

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

        header, body, diff = git_walk.format_commit(
            first,
            0,
            2,
            color=False,
            cwd=self.repo,
        )
        self.assertTrue(header.startswith("[1/2] "))
        self.assertTrue(header.endswith(" first feat"))
        self.assertEqual(body, "")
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
        self.assertIn("-one\n+two\n", cli.stdout)

        empty = subprocess.run(
            [SCRIPT_PATH, "main"],
            cwd=self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            check=True,
        )
        self.assertEqual(empty.stdout, "no commits after main on main\n")

    def test_ssh(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "feat")
        commit_file(self.repo, "a.txt", "하나\n", "first feat")
        # A fake ssh that runs the command in the parent folder of the repository.
        with tempfile.TemporaryDirectory() as bin_dir:
            ssh_path = os.path.join(bin_dir, "ssh")
            with open(ssh_path, "w", encoding="utf-8") as f:
                f.write(
                    "#!/bin/sh\n"
                    '[ "$1" = myserver ] || exit 255\n'
                    f"cd {os.path.dirname(self.repo)}\n"
                    'exec sh -c "$2"\n'
                )
            os.chmod(ssh_path, 0o755)
            env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}")
            name = os.path.basename(self.repo)

            def run_ssh(*args):
                return subprocess.run(
                    [SCRIPT_PATH, "--ssh", *args],
                    cwd=bin_dir,
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True,
                )

            # Without a ref, show the branch checked out on the server.
            shown = run_ssh(f"myserver:{name}")
            self.assertEqual(shown.returncode, 0, shown.stderr)
            self.assertTrue(shown.stdout.splitlines()[0].endswith(" first feat"))
            self.assertIn("-base\n+하나\n", shown.stdout)

            from_home = run_ssh(f"myserver:~/{name}")
            self.assertEqual(from_home.stdout, shown.stdout)

            empty = run_ssh(f"myserver:{name}", "main")
            self.assertEqual(empty.stdout, "no commits after main on main\n")

            bad_ref = run_ssh(f"myserver:{name}", "no-such-ref")
            self.assertEqual(bad_ref.returncode, 1)
            self.assertEqual(bad_ref.stdout, "")
            self.assertIn("no-such-ref", bad_ref.stderr)

            no_path = run_ssh("myserver")
            self.assertEqual(no_path.returncode, 2)
            self.assertIn("--ssh needs <host>:<path>", no_path.stderr)

    def test_build_document(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "feat")
        first = commit_file(self.repo, "a.txt", "one\n", "first feat")
        second = commit_file(self.repo, "a.txt", "two\n", "second feat")

        lines, titles, starts = git_walk.build_document(
            [first, second],
            cwd=self.repo,
        )
        self.assertEqual(len(titles), 2)
        self.assertTrue(titles[0].endswith(" first feat"))
        self.assertTrue(titles[1].endswith(" second feat"))
        self.assertEqual(starts[0], 0)
        self.assertEqual(lines[0], titles[0])
        self.assertEqual(lines[1], "")
        self.assertEqual(lines[starts[1] - 1], "")
        self.assertEqual(lines[starts[1]], titles[1])
        self.assertEqual(lines[starts[1] + 1], "")
        self.assertIn("+one", lines[: starts[1]])
        self.assertIn("+two", lines[starts[1] :])

    def test_build_document_with_body(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        commit = commit_file(
            self.repo,
            "a.txt",
            "one\n",
            "with body\n\nfirst\n\nsecond",
        )

        lines, titles, _ = git_walk.build_document([commit], cwd=self.repo)
        self.assertTrue(titles[0].endswith(" with body"))
        self.assertEqual(
            lines[:6],
            [titles[0], "", "    first", "", "    second", ""],
        )
        self.assertTrue(lines[6].startswith("diff --git "))

        colored, colored_titles, _ = git_walk.build_document(
            [commit],
            color=True,
            cwd=self.repo,
        )
        self.assertEqual(colored_titles[0], f"\x1b[33m{titles[0]}\x1b[m")
        self.assertEqual(colored[0], colored_titles[0])
        self.assertEqual(colored[2], "\x1b[33m    first\x1b[m")
        self.assertEqual(colored[4], "\x1b[33m    second\x1b[m")

    def test_expand_tabs(self):
        cases = [
            (" \tx", "        x"),
            ("\x1b[31m-\tx\x1b[m", "\x1b[31m-       x\x1b[m"),
            (
                "\x1b[32m+\x1b[m\t\x1b[32mx\ty\x1b[m",
                "\x1b[32m+\x1b[m       \x1b[32mx       y\x1b[m",
            ),
        ]
        for line, want in cases:
            self.assertEqual(git_walk.expand_tabs(line), want)

    def test_render_frame(self):
        frame = git_walk.render_frame(
            "[1/2] abc first",
            ["[1/2] abc first", "\t+added", "-removed", "extra"],
            0,
            4,
        )
        rows = frame.split("\r\n")
        self.assertEqual(len(rows), 4)
        self.assertIn("[1/2] abc first\x1b[0m\x1b[K", rows[0])
        self.assertNotIn("\x1b[7m", rows[0])
        self.assertEqual(rows[1], "        +added\x1b[0m\x1b[K")
        self.assertEqual(rows[2], "-removed\x1b[0m\x1b[K")
        self.assertTrue(rows[3].startswith("extra\x1b[0m\x1b[K"))

    def test_interactive_viewer_quits_on_q(self):
        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "feat")
        commit_file(self.repo, "a.txt", "one\n", "first feat")

        master_fd, slave_fd = pty.openpty()
        try:
            proc = subprocess.Popen(
                [SCRIPT_PATH, "feat"],
                cwd=self.repo,
                stdin=slave_fd,
                stdout=slave_fd,
                stderr=slave_fd,
            )
            os.close(slave_fd)
            slave_fd = None
            output = b""
            sent_quit = False
            while True:
                ready, _, _ = select.select([master_fd], [], [], 5.0)
                self.assertTrue(ready, "timed out reading from viewer pty")
                try:
                    chunk = os.read(master_fd, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                output += chunk
                if not sent_quit and b"[1/1]" in output:
                    os.write(master_fd, b"q")
                    sent_quit = True
            self.assertEqual(proc.wait(timeout=5), 0)
            text = output.decode("utf-8", errors="replace")
            self.assertIn("\x1b[?1049h", text)
            self.assertIn("\x1b[>9u", text)
            self.assertIn("\x1b[<u", text)
            self.assertEqual(text.count("first feat"), 1)
            self.assertIn("one\x1b[m\x1b[0m\x1b[K\r\n\x1b[7m(END)\x1b[m", text)
            self.assertIn("\x1b[?1049l", text)
        finally:
            if slave_fd is not None:
                os.close(slave_fd)
            os.close(master_fd)

    def test_read_key_and_next_scroll(self):
        read_fd, write_fd = os.pipe()
        try:
            os.write(write_fd, b"\x1b[6~\x1b[A\x1b\x1b[5~\x1b[32;2uq")
            self.assertEqual(git_walk.read_key(read_fd), "\x1b[6~")
            self.assertEqual(git_walk.read_key(read_fd), "\x1b[A")
            self.assertEqual(git_walk.read_key(read_fd), "\x1b\x1b[5~")
            self.assertEqual(git_walk.read_key(read_fd), "\x1b[32;2u")
            self.assertEqual(git_walk.read_key(read_fd), "q")
        finally:
            os.close(read_fd)
            os.close(write_fd)

        self.assertEqual(git_walk.next_scroll(0, "j", 50, 10), 1)
        self.assertEqual(git_walk.next_scroll(0, "\x1b[A", 50, 10), 0)
        self.assertEqual(git_walk.next_scroll(5, "\x1b[6~", 50, 10), 15)
        self.assertEqual(git_walk.next_scroll(5, "f", 50, 10), 15)
        self.assertEqual(git_walk.next_scroll(15, "\x1b[5~", 50, 10), 5)
        self.assertEqual(git_walk.next_scroll(15, "\x1b[32;2u", 50, 10), 5)
        self.assertEqual(git_walk.next_scroll(15, "\x1b[27;2;32~", 50, 10), 5)
        self.assertEqual(git_walk.next_scroll(15, "G", 50, 10), 40)
        self.assertEqual(git_walk.next_scroll(40, "g", 50, 10), 0)

    def test_normalize_key(self):
        self.assertEqual(git_walk.normalize_key("\x1b[113u"), "q")
        self.assertEqual(git_walk.normalize_key("\x1b[113;65u"), "q")
        self.assertEqual(git_walk.normalize_key("\x1b[13u"), "\r")
        self.assertEqual(git_walk.normalize_key("\x1b[27u"), "\x1b")
        self.assertEqual(git_walk.normalize_key("\x1b[103;2u"), "G")
        self.assertEqual(git_walk.normalize_key("\x1b[99;5u"), "\x03")
        self.assertEqual(git_walk.normalize_key("\x1b[32;2u"), "\x1b[32;2u")
        self.assertEqual(git_walk.normalize_key("\x1b[5;3~"), "\x1b[5;3~")
        self.assertEqual(git_walk.normalize_key("j"), "j")

    def test_commit_jumps_with_alt_pgup_and_pgdown(self):
        jump = git_walk.next_commit_scroll
        starts = [0, 10, 20]
        self.assertEqual(git_walk.current_commit(starts, 0), 0)
        self.assertEqual(git_walk.current_commit(starts, 15), 1)
        self.assertEqual(git_walk.current_commit(starts, 25), 2)
        self.assertEqual(jump(0, "\x1b[5;3~", starts), 0)
        self.assertEqual(jump(0, "\x1b[6;3~", starts), 10)
        self.assertEqual(jump(15, "\x1b\x1b[6~", starts), 20)
        self.assertEqual(jump(25, "\x1b[6;3~", starts), 25)
        self.assertEqual(jump(15, "\x1b[5;3~", starts), 10)
        self.assertEqual(jump(10, "\x1b\x1b[5~", starts), 0)
        self.assertEqual(jump(15, "j", starts), 15)

        commit_file(self.repo, "a.txt", "base\n", "base commit")
        run_git(self.repo, "checkout", "-b", "feat")
        commit_file(self.repo, "a.txt", "one\n", "first feat")
        commit_file(self.repo, "a.txt", "two\n", "second feat")

        master_fd, slave_fd = pty.openpty()
        try:
            proc = subprocess.Popen(
                [SCRIPT_PATH, "feat"],
                cwd=self.repo,
                stdin=slave_fd,
                stdout=slave_fd,
                stderr=slave_fd,
            )
            os.close(slave_fd)
            slave_fd = None
            output = b""
            stage = 0
            first_header = b"\x1b[H\x1b[?7l\x1b[33m[1/2]"
            second_header = b"\x1b[H\x1b[?7l\x1b[33m[2/2]"
            while True:
                ready, _, _ = select.select([master_fd], [], [], 5.0)
                self.assertTrue(ready, "timed out reading from viewer pty")
                try:
                    chunk = os.read(master_fd, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                output += chunk
                if stage == 0 and first_header in output:
                    os.write(master_fd, b"\x1b[6;3~")
                    stage = 1
                elif stage == 1 and second_header in output:
                    second_pos = output.index(second_header)
                    os.write(master_fd, b"\x1b[5;3~")
                    stage = 2
                elif stage == 2 and first_header in output[second_pos:]:
                    os.write(master_fd, b"q")
                    stage = 3
            self.assertEqual(proc.wait(timeout=5), 0)
            self.assertEqual(stage, 3)
        finally:
            if slave_fd is not None:
                os.close(slave_fd)
            os.close(master_fd)


if __name__ == "__main__":
    unittest.main()
