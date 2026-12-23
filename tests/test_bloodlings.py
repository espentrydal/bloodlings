"""Unit and repository integrity tests for the bloodlings runner."""

from __future__ import annotations

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "bloodlings"


def load_bloodlings_module():
    loader = importlib.machinery.SourceFileLoader("bloodlings_mod", str(SCRIPT_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


bl = load_bloodlings_module()


class TestRepositoryIntegrity(unittest.TestCase):
    def test_manifest_matches_disk_and_dir_prefixes_are_unique(self) -> None:
        data = json.loads((REPO_ROOT / "exercises.json").read_text(encoding="utf-8"))
        exercises = data["exercises"]
        self.assertGreater(len(exercises), 0)

        names = [ex["name"] for ex in exercises]
        self.assertEqual(len(names), len(set(names)), "duplicate exercise names")

        manifest_ex = {ex["path"] for ex in exercises}
        manifest_sol = {ex["solution"] for ex in exercises}
        disk_ex = {str(p.relative_to(REPO_ROOT)) for p in (REPO_ROOT / "exercises").rglob("*.blood")}
        disk_sol = {str(p.relative_to(REPO_ROOT)) for p in (REPO_ROOT / "solutions").rglob("*.blood")}

        self.assertEqual(manifest_ex, disk_ex)
        self.assertEqual(manifest_sol, disk_sol)

        prefixes: list[str] = []
        for topic_dir in sorted((REPO_ROOT / "exercises").iterdir()):
            if not topic_dir.is_dir():
                continue
            self.assertTrue((topic_dir / "README.md").is_file(), f"missing README in {topic_dir}")
            m = re.match(r"^(\d+)_", topic_dir.name)
            if m:
                prefixes.append(m.group(1))
        self.assertEqual(len(prefixes), len(set(prefixes)), f"duplicate numeric prefixes: {prefixes}")


class TestRunnerUnit(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        (self.root / "exercises").mkdir()
        (self.root / "solutions").mkdir()
        (self.root / "exercises" / "ex1.blood").write_text("ex1\n", encoding="utf-8")
        (self.root / "exercises" / "ex2.blood").write_text("ex2\n", encoding="utf-8")
        (self.root / "solutions" / "ex1.blood").write_text("sol1\n", encoding="utf-8")
        (self.root / "solutions" / "ex2.blood").write_text("sol2\n", encoding="utf-8")

        self.exercises = [
            {
                "name": "ex1",
                "path": "exercises/ex1.blood",
                "solution": "solutions/ex1.blood",
                "mode": "test",
                "starts_passing": True,
                "hint": "hint one",
            },
            {
                "name": "ex2",
                "path": "exercises/ex2.blood",
                "solution": "solutions/ex2.blood",
                "mode": "test",
                "hint": "hint two",
            },
        ]
        (self.root / "exercises.json").write_text(
            json.dumps({"exercises": self.exercises}),
            encoding="utf-8",
        )

        self.patches = [
            mock.patch.object(bl, "ROOT", self.root),
            mock.patch.object(bl, "MANIFEST", self.root / "exercises.json"),
            mock.patch.object(bl, "STATE_FILE", self.root / ".bloodlings-state.txt"),
            mock.patch.object(bl, "RUN_DIR", self.root / ".bloodlings-run"),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self) -> None:
        for p in reversed(self.patches):
            p.stop()
        self.tmpdir.cleanup()

    def test_state_roundtrip_and_invalid_entries(self) -> None:
        curr, done = bl.load_state(self.exercises)
        self.assertEqual(curr, "ex1")
        self.assertEqual(done, set())

        bl.save_state("ex2", {"ex2", "ex1"}, self.exercises)
        curr, done = bl.load_state(self.exercises)
        self.assertEqual(curr, "ex2")
        self.assertEqual(done, {"ex1", "ex2"})

        (self.root / ".bloodlings-state.txt").write_text(
            "DON'T EDIT THIS FILE!\nghost\nex2\nremoved\n",
            encoding="utf-8",
        )
        curr, done = bl.load_state(self.exercises)
        self.assertEqual(curr, "ex1")
        self.assertEqual(done, {"ex2"})

    def test_rewrite_paths_relative_and_absolute(self) -> None:
        run_dir = self.root / ".bloodlings-run" / "exercises" / "ex1"
        raw = f"err at {run_dir}/src/exercise.blood:3:1 and src/exercise.blood:5:2"
        got = bl.rewrite_paths(raw, "exercises/ex1.blood", run_dir=run_dir)
        self.assertEqual(got, "err at exercises/ex1.blood:3:1 and exercises/ex1.blood:5:2")

    def test_next_pending_name_wraps_and_exhausts(self) -> None:
        self.assertEqual(bl.next_pending_name(self.exercises, {"ex1"}, 0), "ex2")
        self.assertEqual(bl.next_pending_name(self.exercises, {"ex2"}, 1), "ex1")
        self.assertIsNone(bl.next_pending_name(self.exercises, {"ex1", "ex2"}, 0))

    def test_print_list_aligns_columns_with_ansi_color(self) -> None:
        ansi_re = re.compile(r"\033\[[0-9;]*m")
        buf = io.StringIO()
        with mock.patch.object(bl, "use_color", return_value=True), contextlib.redirect_stdout(buf):
            bl.print_list(self.exercises, current="ex1", done={"ex1"})
        lines = [ansi_re.sub("", line) for line in buf.getvalue().splitlines() if "exercises/" in line]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0].index("exercises/"), lines[1].index("exercises/"))

    def test_non_compiler_commands_do_not_require_blood(self) -> None:
        with mock.patch.object(bl, "find_blood", side_effect=bl.BloodlingsError("no blood", 1)):
            for argv in (
                ["bloodlings", "help"],
                ["bloodlings", "hint"],
                ["bloodlings", "hint", "ex2"],
                ["bloodlings", "list"],
                ["bloodlings", "jump", "ex2"],
                ["bloodlings", "solution", "ex1"],
            ):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = bl.main(argv)
                self.assertEqual(rc, 0, f"failed for {argv}: {buf.getvalue()}")

    def test_invalid_cli_args_return_exit_code_2(self) -> None:
        for argv in (
            ["bloodlings", "verify", "--bogus"],
            ["bloodlings", "hint", "ex1", "extra"],
            ["bloodlings", "unknown-cmd"],
        ):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = bl.main(argv)
            self.assertEqual(rc, 2, f"expected rc=2 for {argv}")

    def test_cmd_run_discards_done_on_failure(self) -> None:
        bl.save_state("ex1", {"ex1"}, self.exercises)
        buf = io.StringIO()
        with mock.patch.object(bl, "check_one", return_value=(False, "boom")), contextlib.redirect_stdout(buf):
            rc = bl.cmd_run("/fake/blood", self.exercises, "ex1")
        self.assertEqual(rc, 1)
        _, done = bl.load_state(self.exercises)
        self.assertNotIn("ex1", done)

    def test_cmd_solution_missing_file_returns_1(self) -> None:
        (self.root / "solutions" / "ex1.blood").unlink()
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = bl.cmd_solution(self.exercises, "ex1")
        self.assertEqual(rc, 1)
        self.assertIn("missing solution file", err.getvalue())

    def test_reset_exercise_uses_git_checkout_head(self) -> None:
        fake_proc = mock.Mock(returncode=0, stdout="")
        done = {"ex1"}
        with mock.patch("subprocess.run", return_value=fake_proc) as run_mock:
            ok, msg = bl.reset_exercise(self.exercises[0], done, self.exercises, "ex1")
        self.assertTrue(ok)
        self.assertIn("Reset ex1", msg)
        self.assertNotIn("ex1", done)
        run_mock.assert_called_once_with(
            ["git", "checkout", "HEAD", "--", "exercises/ex1.blood"],
            cwd=self.root,
            stdout=bl.subprocess.PIPE,
            stderr=bl.subprocess.STDOUT,
            text=True,
        )

    def test_watch_preserves_reset_message_and_handles_list_and_missing_solution(self) -> None:
        (self.root / "exercises" / "README.md").write_text("# Topic\nSee `blood guide language`.\n", encoding="utf-8")
        (self.root / "solutions" / "ex1.blood").unlink()
        keys = iter(["d", "s", "l", "l", "x", "q"])
        prompts = iter(["", "nope"])
        rendered_messages: list[str] = []

        def fake_render(ex, idx, total, ok, out, done, manual_run, message=""):
            rendered_messages.append(message)

        fake_stdin = mock.Mock()
        fake_stdin.isatty.return_value = True
        fake_stdin.fileno.return_value = 0

        with (
            mock.patch.object(bl.sys, "stdin", fake_stdin),
            mock.patch.object(bl.termios, "tcgetattr", return_value=[]),
            mock.patch.object(bl.termios, "tcsetattr"),
            mock.patch.object(bl.tty, "setcbreak"),
            mock.patch.object(bl, "check_one", return_value=(False, "fail")) as check_mock,
            mock.patch.object(bl, "read_key_with_timeout", side_effect=lambda _: next(keys)),
            mock.patch.object(bl, "prompt_line", side_effect=lambda *_: next(prompts)),
            mock.patch.object(bl, "reset_exercise", return_value=(True, "Reset ex1 (exercises/ex1.blood)")),
            mock.patch.object(bl, "render_watch_view", side_effect=fake_render),
            mock.patch.object(bl, "clear_screen"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            rc = bl.cmd_watch("/fake/blood", self.exercises, manual_run=True)

        self.assertEqual(rc, 0)
        # Initial check + 1 recheck after 'x' (NOT after 'd', 's', or 'l' with empty/invalid input)
        self.assertEqual(check_mock.call_count, 2)
        self.assertTrue(any("Topic docs (exercises/README.md):" in m for m in rendered_messages))
        self.assertIn("Missing solution file: solutions/ex1.blood", rendered_messages)
        self.assertIn("Unknown exercise: nope", rendered_messages)
        self.assertIn("Reset ex1 (exercises/ex1.blood)", rendered_messages)


if __name__ == "__main__":
    unittest.main()
