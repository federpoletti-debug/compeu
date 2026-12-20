"""Bitcoin anchors: stamping, completing and checking proofs, with no network.

FakeCalendar answers as the OpenTimestamps calendars do: a submitted digest gets
a pending promise at the calendar's address; once "Bitcoin has confirmed", the
same commitment gets a path to a block header attestation.
"""

import subprocess

from opentimestamps.calendar import CommitmentNotFoundError, UrlWhitelist
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation, PendingAttestation
from opentimestamps.core.op import OpAppend, OpSHA256
from opentimestamps.core.timestamp import Timestamp

from compeu import anchor, ledger

POOLS = ("https://a.pool.test", "https://b.pool.test", "https://c.pool.test", "https://d.pool.test")
WHITELIST = UrlWhitelist(["https://*.calendar.test"])


class FakeCalendar:
    height: int | None = None  # set to "confirm in Bitcoin"
    down: set[str] = set()

    def __init__(self, url: str):
        self.url = url

    def submit(self, digest, timeout=None):
        if self.url in self.down:
            raise OSError("connection refused")
        ts = Timestamp(digest)
        leaf = ts.ops.add(OpAppend(self.url.encode())).ops.add(OpSHA256())
        name = self.url.split("//")[1].split(".")[0]
        leaf.attestations.add(PendingAttestation(f"https://{name}.calendar.test"))
        return ts

    def get_timestamp(self, commitment, timeout=None):
        if self.height is None:
            raise CommitmentNotFoundError("Pending confirmation in Bitcoin blockchain")
        ts = Timestamp(commitment)
        ts.ops.add(OpSHA256()).attestations.add(BitcoinBlockHeaderAttestation(self.height))
        return ts


def _calendars(height=None, down=()):
    cls = type("Cal", (FakeCalendar,), {"height": height, "down": set(down)})
    return cls


def _ledger(n_runs: int = 2, n_fix: int = 3):
    for i in range(n_runs):
        ledger.append_chained(ledger.runs_file(), {"run": f"r{i}", "results": []})
    for i in range(n_fix):
        ledger.append_chained(ledger.fixings_file(), {"date": "2026-12-19", "index": f"I{i}"})


def _run(height=None, down=(), today="2026-12-19"):
    return anchor.run(
        connect=_calendars(height, down), calendars=POOLS, whitelist=WHITELIST, today=today
    )


def test_the_day_is_anchored_and_checks_out(tmp_root):
    _ledger()
    notes, ok = _run()
    assert ok, notes
    (a,) = anchor.anchors()
    assert a["file"] == "2026-12-19.txt" and a["proof"] == "2026-12-19.txt.ots"
    assert a["fixings"] == [3, ledger.fixings()[-1]["hash"]]
    assert a["runs"] == [2, ledger.runs()[-1]["hash"]]
    assert a["bitcoin"] is None
    assert a["pending"] == [f"https://{p}.calendar.test" for p in "abcd"]
    assert anchor.verify() == []


def test_a_later_run_completes_the_proof(tmp_root):
    _ledger()
    _run()
    pending = (anchor.anchors_dir() / "2026-12-19.txt.ots").read_bytes()
    notes, ok = _run(height=927_000)
    assert ok
    assert any("Bitcoin block 927000" in n for n in notes)
    assert anchor.anchors()[0]["bitcoin"] == 927_000
    done = (anchor.anchors_dir() / "2026-12-19.txt.ots").read_bytes()
    assert anchor.proof_only_grew(pending, done)
    assert not anchor.proof_only_grew(done, pending)
    assert anchor.verify() == []
    # Same heads: nothing new is anchored.
    assert len(anchor.anchor_files()) == 1


def test_too_few_calendars_leave_nothing_behind(tmp_root):
    _ledger()
    notes, ok = _run(down=POOLS[1:])
    assert not ok
    assert "1 of 4 calendars" in notes[-1]
    assert list(anchor.anchors_dir().iterdir()) == []


def test_new_heads_the_same_day_get_their_own_anchor(tmp_root):
    _ledger()
    _run()
    ledger.append_chained(ledger.runs_file(), {"run": "r9", "results": []})
    _run()
    names = [p.name for p in anchor.anchor_files()]
    assert names == ["2026-12-19.txt", "2026-12-19-2.txt"]
    assert anchor.anchors()[1]["runs"][0] == 3
    assert anchor.verify() == []


def test_calendars_outside_the_whitelist_are_not_asked(tmp_root):
    _ledger()
    anchor.run(connect=_calendars(), calendars=POOLS, whitelist=UrlWhitelist(["https://x.test"]))
    ots = anchor.anchor_files()[0].with_suffix(".txt.ots")
    assert not anchor.upgrade(ots, _calendars(height=5), UrlWhitelist(["https://x.test"]))
    assert anchor.upgrade(ots, _calendars(height=5), WHITELIST)


def test_verify_catches_an_edited_anchor_or_a_rewritten_chain(tmp_root):
    _ledger()
    _run()
    txt = anchor.anchor_files()[0]
    good = txt.read_text(encoding="utf-8")
    txt.write_text(good.replace("day 2026-12-19", "day 2026-12-18"), encoding="utf-8")
    assert any("not for 2026-12-19.txt" in e for e in anchor.verify())
    txt.write_text(good, encoding="utf-8")
    # A chain cut short no longer has the anchored head.
    lines = ledger.fixings_file().read_text(encoding="utf-8").splitlines(keepends=True)
    ledger.fixings_file().write_text("".join(lines[:2]), encoding="utf-8")
    assert any("record 3 does not have the hash" in e for e in anchor.verify())


def test_git_check_lets_a_proof_grow_but_not_change(tmp_root):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_root, check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    _ledger()
    _run()
    git("add", "-A")
    git("commit", "-qm", "pending proof")
    _run(height=927_000)
    assert ledger.verify_append_only("HEAD") == []
    # A proof for other content in its place is refused.
    ots = anchor.anchors_dir() / "2026-12-19.txt.ots"
    other = anchor.anchors_dir() / "other.txt"
    other.write_text("something else\n", encoding="utf-8")
    anchor.stamp(other, _calendars(), POOLS)
    ots.write_bytes((anchor.anchors_dir() / "other.txt.ots").read_bytes())
    assert any("proof changed" in e for e in ledger.verify_append_only("HEAD"))
