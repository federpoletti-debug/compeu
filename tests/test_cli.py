"""The daily command survives an ECB outage (as on 15 Nov 2026)."""

from __future__ import annotations

import requests

from compeu import cli


def test_fx_outage_does_not_stop_the_day(monkeypatch, capsys):
    def down(_http):
        raise requests.exceptions.RetryError("too many 503 error responses")

    monkeypatch.setattr(cli.fx, "update", down)
    assert cli._fx(None) == 0
    assert "ECB unreachable" in capsys.readouterr().out
