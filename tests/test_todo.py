import os
import subprocess
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(ROOT_DIR, "bin", "todo")


class TodoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as f:
            f.write(content)

    def run_todo(self, *args):
        result = subprocess.run(
            [SCRIPT_PATH, *args],
            cwd=self.dir,
            stdout=subprocess.PIPE,
            universal_newlines=True,
        )
        return result.returncode, result.stdout

    def test_wrapped_summary(self):
        self.write(
            "TODO.md",
            "# TODO\n\n- first part\n  second part (`TODO-a.md`)\n- next\n",
        )
        self.write("TODO-a.md", "# A\n\n- child\n  wrapped\n")
        code, out = self.run_todo()
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            "# TODO\n\n"
            "- first part second part (`TODO-a.md`)\n"
            "  - child wrapped\n"
            "- next\n",
        )

    def test_verbose_body(self):
        self.write(
            "TODO.md",
            "# TODO\n\n"
            "- task\n\n"
            "  first para\n  more\n\n"
            "  second para\n\n"
            "  - child\n"
            "- other\n",
        )
        code, out = self.run_todo()
        self.assertEqual(code, 0)
        self.assertEqual(out, "# TODO\n\n- task\n  - child\n- other\n")
        code, out = self.run_todo("-v")
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            "# TODO\n\n"
            "- task\n"
            "  first para\n  more\n\n"
            "  second para\n"
            "  - child\n"
            "- other\n",
        )

    def test_missing_ref(self):
        self.write("TODO.md", "# TODO\n\n- gone (`TODO-x.md`)\n")
        code, out = self.run_todo()
        self.assertEqual(code, 1)
        self.assertIn("  - [missing: TODO-x.md]\n", out)


if __name__ == "__main__":
    unittest.main()
