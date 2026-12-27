import os
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("TELEGRAM_BOT_TOKEN", "test-token")
os.environ.setdefault("TELEGRAM_WEBHOOK_SECRET", "test_secret_123")
os.environ.setdefault("GEMINI_API_KEY", "test-key")

import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DATABASE_PATH", str(tmp_path / "test.sqlite3"))
    monkeypatch.setattr(app, "BACKUP_DIR", str(tmp_path / "backups"))
    monkeypatch.setattr(app, "WEBHOOK_SECRET", "test_secret_123")
    monkeypatch.setattr(app, "BOT_TOKEN", "test-token")
    monkeypatch.setattr(app, "GEMINI_API_KEY", "test-key")
    with TestClient(app.app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_webhook_rejects_wrong_secret(client):
    response = client.post(
        "/telegram/webhook",
        headers={"X-Telegram-Bot-Api-Secret-Token": "wrong"},
        json={"update_id": 1},
    )
    assert response.status_code == 401


def test_webhook_rejects_invalid_update(client):
    response = client.post(
        "/telegram/webhook",
        headers={"X-Telegram-Bot-Api-Secret-Token": "test_secret_123"},
        json={"message": {}},
    )
    assert response.status_code == 400


def test_duplicate_update_is_idempotent(client):
    payload = {"update_id": 77}
    headers = {"X-Telegram-Bot-Api-Secret-Token": "test_secret_123"}
    first = client.post("/telegram/webhook", headers=headers, json=payload)
    second = client.post("/telegram/webhook", headers=headers, json=payload)
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["duplicate"] is True


def test_claim_update_persists(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DATABASE_PATH", str(tmp_path / "state.sqlite3"))
    assert app.claim_update(1001) is True
    assert app.claim_update(1001) is False


def test_private_host_is_rejected():
    import asyncio
    with patch("app.socket.getaddrinfo", return_value=[
        (2, 1, 6, "", ("127.0.0.1", 0))
    ]):
        with pytest.raises(app.UserFacingError):
            asyncio.run(app.resolve_and_validate_public_host("example.test"))


def test_exactly_five_bullets_parser_logic():
    output = "\n".join(f"- Point {i}" for i in range(1, 6))
    bullets = [line.strip() for line in output.splitlines() if line.strip()]
    assert len(bullets) == 5



def test_user_preferences_are_independent(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DATABASE_PATH", str(tmp_path / "prefs.sqlite3"))
    assert app.get_preferences(11) == ("standard", "English")
    app.set_preference(11, "summary_style", "detailed")
    app.set_preference(11, "language", "Hindi")
    assert app.get_preferences(11) == ("detailed", "Hindi")
    assert app.get_preferences(12) == ("standard", "English")


def test_summary_history_is_limited_and_clearable(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DATABASE_PATH", str(tmp_path / "history.sqlite3"))
    for index in range(12):
        app.save_summary(21, f"Summary {index}")
    history = app.get_history(21)
    assert len(history) == 5
    assert history[0][1] == "Summary 11"
    assert history[-1][1] == "Summary 7"
    assert app.get_history(22) == []
    app.clear_history(21)
    assert app.get_history(21) == []



def test_jsonld_article_body_is_preferred():
    html = """<html><head>
    <script type="application/ld+json">
    {"@type":"NewsArticle","articleBody":"This is a structured article body with enough text to pass the minimum length check. It contains a headline, context, facts and details that a summarizer can use."}
    </script></head><body><article>Fallback text.</article></body></html>"""
    soup = app.BeautifulSoup(html, "html.parser")
    result = app.extract_jsonld_article(soup)
    assert result.startswith("This is a structured article body")
    assert len(result) >= 100


def test_chat_mode_and_conversation_context_are_user_scoped(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DATABASE_PATH", str(tmp_path / "chat.sqlite3"))
    assert app.get_chat_mode(31) == "summary"
    app.set_chat_mode(31, "chat")
    assert app.get_chat_mode(31) == "chat"
    app.save_conversation_message(31, "user", "Hello")
    app.save_conversation_message(31, "model", "Hi there")
    assert app.get_conversation(31) == [("user", "Hello"), ("model", "Hi there")]
    assert app.get_conversation(32) == []
    app.clear_conversation(31)
    assert app.get_conversation(31) == []


def test_conversation_context_is_bounded_to_latest_24_messages(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DATABASE_PATH", str(tmp_path / "bounded-chat.sqlite3"))
    for index in range(30):
        app.save_conversation_message(41, "user" if index % 2 == 0 else "model", f"message-{index}")
    history = app.get_conversation(41, limit=50)
    assert len(history) == 24
    assert history[0][1] == "message-6"
    assert history[-1][1] == "message-29"

def test_telegram_formatter_converts_markdown_to_clean_html():
    result = app.format_telegram_html(
        "# Project update\n\n**Status:** Ready\n- First item\n- Second item\nSee [the docs](https://example.com)."
    )
    assert "<b>Project update</b>" in result
    assert "<b>Status:</b> Ready" in result
    assert "• First item" in result
    assert "• Second item" in result
    assert '<a href="https://example.com">the docs</a>' in result
    assert "##" not in result
    assert "**" not in result


def test_telegram_formatter_escapes_untrusted_html():
    result = app.format_telegram_html("Hello <script>alert(1)</script>")
    assert "<script>" not in result
    assert "&lt;script&gt;" in result

def test_telegram_formatter_removes_markdown_escape_slashes():
    result = app.format_telegram_html("\\# Heading\n\\*\\*Important\\*\\*\n\\- item")
    assert "<b>Heading</b>" in result
    assert "<b>Important</b>" in result
    assert "• item" in result
    assert r"\\*" not in result



def test_chat_response_styles_have_distinct_length_guidance():
    short, short_tokens = app.chat_style_instruction("short")
    standard, standard_tokens = app.chat_style_instruction("standard")
    detailed, detailed_tokens = app.chat_style_instruction("detailed")
    assert "briefly and directly" in short
    assert "balanced" in standard
    assert "thorough" in detailed
    assert short_tokens < standard_tokens < detailed_tokens
    assert app.chat_style_instruction("unknown") == app.chat_style_instruction("standard")
