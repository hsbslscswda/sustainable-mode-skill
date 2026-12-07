from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from scripts.relay import Refused, step


ROOT = Path(__file__).resolve().parents[1]


class RecoveryTest(unittest.TestCase):
    def test_abrupt_exit_and_resume_same_task(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            db = folder / "relay.sqlite3"
            def run(verb, *args, now=100, **kwargs):
                return step(db, verb, *args, now=now, **kwargs)

            run("mode", "solo")
            run("queue", "A", "primary", "pending:task-aaa")
            a = run("claim", "A", "primary", "worker-a")["token"]
            run("submit", a, "a-proof.txt")
            run("advance", "A", "verified", "B", "primary", "pending:task-bbb")
            run("bind", "pending:task-bbb", "wake-b")
            child = subprocess.run([
                sys.executable, "-c",
                "import os,sys; from pathlib import Path; from scripts.relay import step;"
                "db=Path(sys.argv[1]); token=step(db,'claim','B','primary','child',wake='wake-b',now=100)['token'];"
                "(db.parent/'partial.txt').write_text('stage 1 finished');"
                "(db.parent/'old-token').write_text(token);"
                "step(db,'checkpoint',token,'partial.txt',now=100); os._exit(23)",
                str(db),
            ], cwd=ROOT, check=False, timeout=15)
            self.assertEqual(child.returncode, 23)

            old_token = (folder / "old-token").read_text()
            with self.assertRaises(Refused):
                run("recover", "B", "child exited", now=999)
            with self.assertRaises(Refused):
                run("checkpoint", old_token, "late-write.txt", now=1000)

            run("recover", "B", "child exited", now=1000)
            with self.assertRaises(Refused):
                run("claim", "B", "primary", "duplicate", now=1000, wake="wake-b")
            with self.assertRaises(Refused):
                run("claim", "A", "primary", "duplicate", now=1000)
            resumed = run("claim", "B", "primary", "new-worker", now=1000)
            self.assertEqual((resumed["task"], resumed["checkpoint"], resumed["evidence"]),
                             ("B", "partial.txt", None))
            self.assertEqual((folder / resumed["checkpoint"]).read_text(), "stage 1 finished")
            with self.assertRaises(Refused):
                run("checkpoint", old_token, "stale.txt", now=1000)
            run("submit", resumed["token"], "b-proof.txt", now=1000)
            next_slot = run("advance", "B", "verified", "C", "primary", "pending:task-ccc", now=1000)
            self.assertEqual((next_slot["task"], next_slot["checkpoint"]), ("C", None))
            with closing(sqlite3.connect(db)) as con, con:
                history = con.execute("SELECT verb, payload FROM events").fetchall()
            self.assertEqual(sum(verb == "submit" and 'a-proof.txt' in payload
                                 for verb, payload in history), 1)

    def test_migrates_existing_ledger_without_discarding_state(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "old.sqlite3"
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("""CREATE TABLE slot (slot INTEGER PRIMARY KEY, task TEXT, owner TEXT,
                    state TEXT NOT NULL, wake TEXT, token TEXT, expires REAL, evidence TEXT, note TEXT)""")
                con.execute("INSERT INTO slot VALUES (1,'B','primary','blocked',NULL,NULL,NULL,NULL,'offline')")
            state = step(db, "status")
            self.assertEqual((state["task"], state["state"], state["note"], state["checkpoint"]),
                             ("B", "blocked", "offline", None))

    def test_distributed_ledger_copies_match(self):
        canonical = (ROOT / "scripts/relay.py").read_text()
        for name in ("sustainable1", "sustainable2"):
            self.assertEqual((ROOT / ".agents/skills" / name / "scripts/relay.py").read_text(),
                             canonical)


if __name__ == "__main__":
    unittest.main()

