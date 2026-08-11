import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bot


def test_get_admin_ids_parses_csv(monkeypatch):
    monkeypatch.setenv("ADMIN_ID", "123,456")
    assert bot.get_admin_ids() == [123, 456]


def test_build_welcome_caption_uses_fallback_values(monkeypatch):
    monkeypatch.delenv("GROUP_NAME", raising=False)
    monkeypatch.delenv("OWNER_USERNAME", raising=False)
    monkeypatch.setenv("GROUP_ID", "777")

    caption = bot.build_welcome_caption("Ana")

    assert "Ana" in caption
    assert "ANGXLS DATA" in caption
    assert "777" in caption
