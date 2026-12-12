import importlib
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telethon import types


def module():
    try:
        return importlib.import_module("telegram_mcp.tools.stickers")
    except ModuleNotFoundError:
        pytest.fail("sticker tools module is missing")


def document(mime="application/x-tgsticker"):
    return types.Document(
        id=1234567890123456789,
        access_hash=987654321098765432,
        file_reference=b"ref",
        date=datetime.now(timezone.utc),
        mime_type=mime,
        size=123,
        dc_id=2,
        attributes=[
            types.DocumentAttributeSticker(alt="👋", stickerset=types.InputStickerSetID(3, 4)),
            types.DocumentAttributeImageSize(512, 512),
        ],
    )


@pytest.mark.asyncio
async def test_search_returns_reusable_lossless_reference(monkeypatch):
    s = module()
    client = AsyncMock(return_value=SimpleNamespace(stickers=[document()], next_offset=25))
    monkeypatch.setattr(s, "get_client", lambda account=None: client)
    monkeypatch.setattr(s, "ensure_connected", AsyncMock())
    result = await s.search_stickers(query="hello", limit=1)
    assert result["stickers"][0]["document_id"] == "1234567890123456789"
    assert result["stickers"][0]["format"] == "tgs"
    assert result["stickers"][0]["sticker"]["file_reference"] == "726566"
    assert client.call_args.args[0].q == "hello"
    assert result["next_offset"] == 25


@pytest.mark.asyncio
async def test_pack_paginates_and_maps_emoji(monkeypatch):
    s = module()
    client = AsyncMock(
        return_value=SimpleNamespace(
            set=SimpleNamespace(id=3, access_hash=4, title="Hello", short_name="hello"),
            documents=[document(), document("video/webm")],
            packs=[SimpleNamespace(emoticon="👋", documents=[1234567890123456789])],
        )
    )
    monkeypatch.setattr(s, "get_client", lambda account=None: client)
    monkeypatch.setattr(s, "ensure_connected", AsyncMock())
    result = await s.get_sticker_pack(short_name="hello", limit=1)
    assert result["next_offset"] == 1
    assert result["stickers"][0]["emojis"] == ["👋"]
    assert client.call_args.args[0].stickerset.short_name == "hello"


@pytest.mark.asyncio
async def test_incoming_sticker_contains_topic_and_sender(monkeypatch):
    s = module()
    msg = SimpleNamespace(
        id=7,
        document=document("video/webm"),
        sender_id=42,
        date=datetime.now(timezone.utc),
        reply_to=SimpleNamespace(reply_to_msg_id=6, reply_to_top_id=5, forum_topic=True),
    )
    client = AsyncMock()
    client.get_messages.return_value = msg
    monkeypatch.setattr(s, "get_client", lambda account=None: client)
    monkeypatch.setattr(s, "ensure_connected", AsyncMock())
    monkeypatch.setattr(s, "resolve_entity", AsyncMock(return_value="entity"), raising=False)
    result = await s.get_sticker_message(chat_id=-100123, message_id=7)
    assert result["topic_id"] == 5
    assert result["sender_id"] == "42"
    assert result["sticker"]["format"] == "webm"
    assert result["message_id"] == 7


@pytest.mark.asyncio
async def test_send_reference_routes_topic_and_reads_receipt(monkeypatch):
    s = module()
    msg = SimpleNamespace(
        id=8,
        document=document(),
        sender_id=42,
        date=datetime.now(timezone.utc),
        reply_to=SimpleNamespace(reply_to_msg_id=7, reply_to_top_id=5, forum_topic=True),
    )
    client = AsyncMock(return_value=SimpleNamespace(updates=[SimpleNamespace(message=msg)]))
    client.get_messages.return_value = msg
    monkeypatch.setattr(s, "get_client", lambda account=None: client)
    monkeypatch.setattr(s, "ensure_connected", AsyncMock())
    monkeypatch.setattr(s, "resolve_entity", AsyncMock(return_value=types.InputPeerSelf()))
    ref = {
        "document_id": "1234567890123456789",
        "access_hash": "987654321098765432",
        "file_reference": "726566",
    }
    result = await s.send_sticker_document("me", sticker=ref, topic_id=5, reply_to_message_id=7)
    request = client.call_args.args[0]
    assert request.reply_to.top_msg_id == 5
    assert request.reply_to.reply_to_msg_id == 7
    assert request.media.id.id == 1234567890123456789
    client.get_messages.assert_awaited_once()
    assert result["message_id"] == 8
    assert result["transport"] == "mtproto_account"


@pytest.mark.asyncio
async def test_download_reference_preserves_tgs_and_guards_roots(tmp_path, monkeypatch):
    s = module()
    from telegram_mcp import runtime

    root = tmp_path / "allowed"
    root.mkdir()
    monkeypatch.setattr(runtime, "SERVER_ALLOWED_ROOTS", [root])
    client = AsyncMock()

    async def download(location, file):
        from pathlib import Path

        Path(file).write_bytes(b"tgs")
        return file

    client.download_file.side_effect = download
    monkeypatch.setattr(s, "get_client", lambda account=None: client)
    monkeypatch.setattr(s, "ensure_connected", AsyncMock())
    ref = {
        "document_id": "123",
        "access_hash": "456",
        "file_reference": "726566",
        "mime_type": "application/x-tgsticker",
    }
    result = await s.download_sticker(sticker=ref)
    assert result["file_path"].endswith(".tgs")
    assert result["format"] == "tgs"
    result = await s.download_sticker(sticker=ref, file_path=str(tmp_path / "outside.tgs"))
    assert result["error"] == f"Path is outside allowed roots: {root}"
    assert client.download_file.await_count == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "query,emoji,limit,offset",
    [("", "", 2, 0), ("cat", "", 0, 0), ("cat", "", 51, 0), ("cat", "", 2, -1)],
)
async def test_search_rejects_invalid_inputs(query, emoji, limit, offset):
    with pytest.raises(ValueError):
        await module().search_stickers(query=query, emoji=emoji, limit=limit, offset=offset)


@pytest.mark.asyncio
async def test_emoji_search_uses_telegram_emoticon_api(monkeypatch):
    s = module()
    client = AsyncMock(return_value=SimpleNamespace(stickers=[document(), document()]))
    monkeypatch.setattr(s, "get_client", lambda account=None: client)
    monkeypatch.setattr(s, "ensure_connected", AsyncMock())
    result = await s.search_stickers(emoji="👋", limit=1)
    from telethon import functions

    assert isinstance(client.call_args.args[0], functions.messages.GetStickersRequest)
    assert result["next_offset"] == 1


@pytest.mark.asyncio
async def test_reference_rejects_lossy_javascript_numbers():
    s = module()
    with pytest.raises(ValueError, match="must be strings"):
        await s._input_document(
            None, {"document_id": 123, "access_hash": "456", "file_reference": ""}, None, None
        )


@pytest.mark.asyncio
async def test_source_reference_refreshes_original_document(monkeypatch):
    s = module()
    msg = SimpleNamespace(
        id=7, document=document(), sender_id=42, date=datetime.now(timezone.utc), reply_to=None
    )
    client = AsyncMock()
    client.get_messages.return_value = msg
    monkeypatch.setattr(s, "resolve_entity", AsyncMock(return_value=types.InputPeerSelf()))
    ref = await s._input_document(client, None, "me", 7)
    assert ref.id == msg.document.id
    assert ref.file_reference == b"ref"
    with pytest.raises(ValueError, match="not both"):
        await s._input_document(client, {}, "me", 7)
