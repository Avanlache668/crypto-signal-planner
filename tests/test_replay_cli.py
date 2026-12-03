"""Offline CLI acceptance test for a historical send request."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from helpers import NOW, event
from trading_os.event_store import SQLiteEventStore

ROOT = Path(__file__).resolve().parents[1]

# Install before importing the CLI. Fail on socket activity independently of
# the CLI's reported count, and flag even an attempt the CLI catches itself.
GUARDED_CLI = """
import sys

def deny_external_activity(name, _args):
    if name.startswith("socket.") or name in {
        "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec"
    }:
        print(f"REPLAY_EXTERNAL_ATTEMPT: {name}", file=sys.stderr)
        raise RuntimeError(f"offline replay attempted {name}")

sys.addaudithook(deny_external_activity)
from trading_os.cli import main
raise SystemExit(main(sys.argv[1:]))
"""


def dump_database(path: Path) -> tuple[str, ...]:
    # A read-only connection also avoids accidentally creating a missing DB.
    db = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        return tuple(db.iterdump())
    finally:
        db.close()


class OfflineReplayCLITests(unittest.TestCase):
    def test_replay_of_historical_send_request_is_repeatable_and_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp, "replay.sqlite")
            store = SQLiteEventStore(str(db), clock=lambda: NOW)
            try:
                request = {"order_id": "order-1", "quantity": "3"}
                store.append(
                    event("historical-send", "ORDER_SEND_REQUESTED", 1, request),
                    0,
                    ("historical-outbox", "fixture.invalid", request),
                )
                store.append(event("historical-fill", "ORDER_FILLED", 2, {
                    "fill_id": "fill-1", "quantity": "2", "price": "10",
                    "fee_amount": "0.1", "base": "BTC", "quote": "USDT",
                    "fee_asset": "USDT", "side": "buy",
                }), 1)
                self.assertEqual(store.pending_outbox()[0]["attempts"], 0)
            finally:
                store.close()

            before = dump_database(db)
            outputs = []
            for _ in range(2):
                result = subprocess.run(
                    [sys.executable, "-c", GUARDED_CLI, "--db", str(db), "replay"],
                    cwd=ROOT, capture_output=True, text=True, timeout=10,
                )
                self.assertNotIn("REPLAY_EXTERNAL_ATTEMPT", result.stderr, result.stderr)
                self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
                self.assertEqual(dump_database(db), before)
                outputs.append(result.stdout)

            self.assertEqual(outputs[0], outputs[1])
            report = json.loads(outputs[0])
            self.assertEqual(report["events"], 2)
            self.assertEqual(report["external_write_requests"], 0)
            self.assertEqual(report["ledger"]["balances"], {"BTC": "2", "USDT": "-20.1"})
            self.assertEqual(report["ledger"]["fees"], {"USDT": "0.1"})
            self.assertEqual(report["ledger"]["processed_fills"], ["fill-1"])


if __name__ == "__main__":
    unittest.main()
