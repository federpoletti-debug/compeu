"""Bitcoin anchors for the ledger, made with OpenTimestamps.

Once a day the heads of the two hash chains (the last record of fixings.jsonl
and of runs.jsonl) are written to a short text file in ledger/anchors/, and the
file's SHA-256 is sent to the public OpenTimestamps calendars. They gather many
digests into one Merkle tree and write its root into a Bitcoin transaction. The
.ots file beside the text file is the proof. It starts "pending" (the calendars'
promise); a few hours later `anchor` asks the calendars again and stores the
whole path of hash operations from the file to a Bitcoin block header.

Anyone can check a proof without trusting CompEU or the calendars: drop the two
files on https://opentimestamps.org, or run `ots verify` beside a Bitcoin node.
Each head seals every record before it, so a proof shows that the whole record,
up to that day, existed by the time of that block. It does not show that the
records are right.

    uv run compeu anchor     # complete pending proofs, then anchor today's heads
"""

from __future__ import annotations

import hashlib
import os
import queue
import re
import threading
import time
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

from opentimestamps.calendar import DEFAULT_AGGREGATORS, DEFAULT_CALENDAR_WHITELIST, RemoteCalendar
from opentimestamps.core.notary import BitcoinBlockHeaderAttestation, PendingAttestation
from opentimestamps.core.op import OpAppend, OpSHA256
from opentimestamps.core.serialize import BytesDeserializationContext, BytesSerializationContext
from opentimestamps.core.timestamp import DetachedTimestampFile, Timestamp

from . import ledger
from .util import utc_now

USER_AGENT = "compeu-anchor"
MIN_REPLIES = 2  # as the reference client: two calendars must accept the digest
TIMEOUT = 15  # seconds a calendar has to answer
KEEP_ASKING_DAYS = 7  # proofs still pending after this are left alone

HEAD = re.compile(r"^(fixings|runs)\.jsonl record (\d+) (sha256:[0-9a-f]{64})$", re.M)
DAY = re.compile(r"^day (\d{4}-\d{2}-\d{2})$", re.M)
NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.txt$")


class AnchorError(Exception):
    pass


def anchors_dir() -> Path:
    return ledger.ledger_dir() / "anchors"


def _remote(url: str) -> RemoteCalendar:
    return RemoteCalendar(url, user_agent=USER_AGENT)


# ------------------------------------------------------------------ anchor files


def anchor_text(day: str, fixings: list[dict], runs: list[dict]) -> str:
    return (
        "CompEU ledger anchor\n"
        f"day {day}\n"
        f"fixings.jsonl record {len(fixings)} {fixings[-1]['hash']}\n"
        f"runs.jsonl record {len(runs)} {runs[-1]['hash']}\n"
        "Each hash is that record's 'hash' field in ledger/: it seals every earlier record.\n"
    )


def parse_anchor(text: str) -> dict:
    """{'day': ..., 'fixings': (record, hash), 'runs': (record, hash)}; ValueError if malformed."""
    day = DAY.search(text)
    heads = {m.group(1): (int(m.group(2)), m.group(3)) for m in HEAD.finditer(text)}
    if not day or set(heads) != {"fixings", "runs"}:
        raise ValueError("not a CompEU anchor file")
    return {"day": day.group(1), **heads}


def _order(path: Path) -> tuple[str, int]:
    m = NAME.match(path.name)
    return (m.group(1), int(m.group(2) or 1)) if m else (path.name, 0)


def anchor_files() -> list[Path]:
    """The anchor text files, oldest first (2026-12-19.txt before 2026-12-19-2.txt)."""
    folder = anchors_dir()
    return sorted(folder.glob("*.txt"), key=_order) if folder.exists() else []


def _proof_path(txt: Path) -> Path:
    return txt.with_name(txt.name + ".ots")


def _free_name(day: str) -> Path:
    path, n = anchors_dir() / f"{day}.txt", 1
    while path.exists():
        n += 1
        path = anchors_dir() / f"{day}-{n}.txt"
    return path


# ------------------------------------------------------------------ proofs


def read_proof(data: bytes) -> DetachedTimestampFile:
    return DetachedTimestampFile.deserialize(BytesDeserializationContext(data))


def proof_bytes(proof: DetachedTimestampFile) -> bytes:
    ctx = BytesSerializationContext()
    proof.serialize(ctx)
    return ctx.getbytes()


def bitcoin_height(proof: DetachedTimestampFile) -> int | None:
    """The earliest Bitcoin block the proof reaches, or None while it is pending."""
    heights = [
        a.height
        for _, a in proof.timestamp.all_attestations()
        if isinstance(a, BitcoinBlockHeaderAttestation)
    ]
    return min(heights) if heights else None


def pending_calendars(proof: DetachedTimestampFile) -> list[str]:
    return sorted(
        {a.uri for _, a in proof.timestamp.all_attestations() if isinstance(a, PendingAttestation)}
    )


def proof_only_grew(old: bytes, new: bytes) -> bool:
    """An upgraded proof keeps everything it had, for the same file, and only adds."""
    try:
        a, b = read_proof(old), read_proof(new)
    except Exception:  # noqa: BLE001 - any unreadable proof fails the check
        return False
    if a.file_hash_op != b.file_hash_op or a.file_digest != b.file_digest:
        return False
    return set(a.timestamp.all_attestations()) <= set(b.timestamp.all_attestations())


def _ask_all(calls: list[Callable[[], Timestamp]], timeout: float) -> list:
    """Run each call in its own thread; an answer, an exception, or TimeoutError for each.

    A calendar that stalls is left behind in a daemon thread, as the reference
    client does: it never holds up the others or the end of the job.
    """
    answers: queue.Queue = queue.Queue()

    def work(i: int, call: Callable[[], Timestamp]) -> None:
        try:
            answers.put((i, call()))
        except Exception as e:  # noqa: BLE001 - one calendar's failure is reported, not raised
            answers.put((i, e))

    for i, call in enumerate(calls):
        threading.Thread(target=work, args=(i, call), daemon=True).start()
    got: dict[int, object] = {}
    deadline = time.monotonic() + timeout
    while len(got) < len(calls):
        try:
            i, answer = answers.get(timeout=max(0.0, deadline - time.monotonic()))
        except queue.Empty:
            break
        got[i] = answer
    return [got.get(i, TimeoutError("no answer in time")) for i in range(len(calls))]


def stamp(
    path: Path,
    connect: Callable[[str], RemoteCalendar] = _remote,
    calendars: tuple[str, ...] = DEFAULT_AGGREGATORS,
    min_replies: int = MIN_REPLIES,
    timeout: float = TIMEOUT,
) -> list[str]:
    """Send the file's digest to the calendars and write the pending proof beside it."""
    proof = DetachedTimestampFile(OpSHA256(), Timestamp(hashlib.sha256(path.read_bytes()).digest()))
    # A random nonce, as the reference client adds: no calendar sees the file's own digest.
    tip = proof.timestamp.ops.add(OpAppend(os.urandom(16))).ops.add(OpSHA256())
    answers = _ask_all(
        [lambda url=url: connect(url).submit(tip.msg, timeout=timeout) for url in calendars],
        timeout + 5,
    )
    accepted, problems = [], []
    for url, answer in zip(calendars, answers, strict=True):
        if isinstance(answer, Timestamp):
            tip.merge(answer)
            accepted.append(url)
        else:
            problems.append(f"{url}: {answer}")
    if len(accepted) < min_replies:
        raise AnchorError(
            f"{len(accepted)} of {len(calendars)} calendars accepted it ({'; '.join(problems)})"
        )
    _proof_path(path).write_bytes(proof_bytes(proof))
    return accepted


def _with_attestations(stamp: Timestamp):
    """The first stamps down each branch that carry attestations (as `ots upgrade` walks)."""
    if stamp.attestations:
        yield stamp
    else:
        for sub in stamp.ops.values():
            yield from _with_attestations(sub)


def upgrade(
    ots: Path,
    connect: Callable[[str], RemoteCalendar] = _remote,
    whitelist=DEFAULT_CALENDAR_WHITELIST,
    timeout: float = TIMEOUT,
) -> bool:
    """Ask the calendars of a pending proof for its path to Bitcoin; True if it changed."""
    proof = read_proof(ots.read_bytes())
    if bitcoin_height(proof) is not None:
        return False
    known = {a for _, a in proof.timestamp.all_attestations()}
    asks = [
        (sub, att.uri)
        for sub in _with_attestations(proof.timestamp)
        for att in sub.attestations
        if isinstance(att, PendingAttestation) and att.uri in whitelist
    ]
    answers = _ask_all(
        [
            lambda s=sub, u=uri: connect(u).get_timestamp(s.msg, timeout=timeout)
            for sub, uri in asks
        ],
        timeout + 5,
    )
    changed = False
    for (sub, _), answer in zip(asks, answers, strict=True):
        if not isinstance(answer, Timestamp):
            continue
        new = {a for _, a in answer.all_attestations()} - known
        if new:
            sub.merge(answer)
            known |= new
            changed = True
    if changed:
        ots.write_bytes(proof_bytes(proof))
    return changed


# ------------------------------------------------------------------ the daily step


def run(
    connect: Callable[[str], RemoteCalendar] = _remote,
    calendars: tuple[str, ...] = DEFAULT_AGGREGATORS,
    whitelist=DEFAULT_CALENDAR_WHITELIST,
    today: str | None = None,
) -> tuple[list[str], bool]:
    """Complete the recent pending proofs, then anchor the current heads if they are new.

    Returns notes for the log and False if today's heads could not be anchored.
    """
    day = today or utc_now().date().isoformat()
    since = (date.fromisoformat(day) - timedelta(days=KEEP_ASKING_DAYS)).isoformat()
    notes: list[str] = []
    for txt in anchor_files():
        ots = _proof_path(txt)
        if not ots.exists() or _order(txt)[0] < since:
            continue
        try:
            changed = upgrade(ots, connect, whitelist)
        except Exception as e:  # noqa: BLE001 - a bad answer must not stop the day's anchor
            notes.append(f"{ots.name}: calendars not asked: {e}")
            continue
        height = bitcoin_height(read_proof(ots.read_bytes()))
        if changed and height is not None:
            notes.append(f"{ots.name}: complete, in Bitcoin block {height}")
        elif height is None:
            notes.append(f"{ots.name}: still pending")

    fixings, runs = ledger.fixings(), ledger.runs()
    if not fixings or not runs:
        notes.append("nothing to anchor yet")
        return notes, True
    text = anchor_text(day, fixings, runs)
    heads = parse_anchor(text)
    for txt in anchor_files():
        try:
            old = parse_anchor(txt.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if (old["fixings"], old["runs"]) == (heads["fixings"], heads["runs"]):
            notes.append(f"the current heads are already anchored in {txt.name}")
            return notes, True
    path = _free_name(day)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    try:
        accepted = stamp(path, connect, calendars)
    except AnchorError as e:
        path.unlink()  # no proof, no anchor: the next run tries again
        notes.append(f"{path.name}: not anchored: {e}")
        return notes, False
    notes.append(
        f"{path.name}: sent to {len(accepted)} calendars, pending until Bitcoin confirms (hours)"
    )
    return notes, True


# ------------------------------------------------------------------ reading and checking


def anchors() -> list[dict]:
    """Every anchor, oldest first: its day, the heads it seals and the state of its proof."""
    out = []
    for txt in anchor_files():
        try:
            a = parse_anchor(txt.read_text(encoding="utf-8"))
        except ValueError:
            continue
        ots = _proof_path(txt)
        proof = read_proof(ots.read_bytes()) if ots.exists() else None
        out.append(
            {
                "file": txt.name,
                "proof": ots.name if proof else None,
                "day": a["day"],
                "fixings": list(a["fixings"]),
                "runs": list(a["runs"]),
                "bitcoin": bitcoin_height(proof) if proof else None,
                "pending": pending_calendars(proof) if proof else [],
            }
        )
    return out


def verify() -> list[str]:
    """Each anchor must name real chain records, and its proof must be for that file."""
    errors = []
    chains = {"fixings": ledger.fixings(), "runs": ledger.runs()}
    folder = anchors_dir()
    texts = anchor_files()
    for txt in texts:
        rel = f"anchors/{txt.name}"
        data = txt.read_bytes()
        try:
            a = parse_anchor(data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            errors.append(f"{rel}: not an anchor file")
            continue
        for name, records in chains.items():
            n, h = a[name]
            if not 1 <= n <= len(records) or records[n - 1]["hash"] != h:
                errors.append(f"{rel}: {name}.jsonl record {n} does not have the hash {h}")
        ots = _proof_path(txt)
        if not ots.exists():
            errors.append(f"{rel}: its proof {ots.name} is missing")
            continue
        try:
            proof = read_proof(ots.read_bytes())
        except Exception as e:  # noqa: BLE001
            errors.append(f"anchors/{ots.name}: unreadable proof: {e}")
            continue
        if not isinstance(proof.file_hash_op, OpSHA256) or (
            proof.file_digest != hashlib.sha256(data).digest()
        ):
            errors.append(f"anchors/{ots.name}: the proof is not for {txt.name}")
    if folder.exists():
        named = {_proof_path(t).name for t in texts}
        for ots in sorted(folder.glob("*.ots")):
            if ots.name not in named:
                errors.append(f"anchors/{ots.name}: a proof without its anchor file")
    return errors
