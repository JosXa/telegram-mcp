"""Offline tests for direct-chat lookup in contact tools (Issue #297)."""

import json
from types import SimpleNamespace

import pytest
from telethon.tl import functions, types
from telethon.tl.types import User

from telegram_mcp.tools import contacts


def _alice():
    return User(
        id=999, first_name="Alice", last_name="Smith", username="alice_smith", access_hash=1
    )


def _dialog(user_id, unread_count=0):
    return types.Dialog(
        peer=types.PeerUser(user_id),
        top_message=1,
        read_inbox_max_id=0,
        read_outbox_max_id=0,
        unread_count=unread_count,
        unread_mentions_count=0,
        unread_reactions_count=0,
        unread_poll_votes_count=0,
        notify_settings=types.PeerNotifySettings(),
    )


class FakeContactsClient:
    """Telethon client stub that answers contact and per-peer dialog requests."""

    def __init__(self, contacts=(), unread_by_user_id=None):
        self._contacts = list(contacts)
        self._unread_by_user_id = dict(unread_by_user_id or {})
        self.peer_dialog_requests = []

    async def __call__(self, request):
        if isinstance(request, functions.contacts.GetContactsRequest):
            return SimpleNamespace(users=self._contacts)
        assert isinstance(request, functions.messages.GetPeerDialogsRequest)
        user_ids = [dialog_peer.peer.user_id for dialog_peer in request.peers]
        self.peer_dialog_requests.append(user_ids)
        return SimpleNamespace(
            dialogs=[
                _dialog(user_id, self._unread_by_user_id[user_id])
                for user_id in user_ids
                if user_id in self._unread_by_user_id
            ]
        )

    async def get_dialogs(self, **kwargs):
        raise AssertionError("contact tools must not page through every dialog")

    async def get_common_chats(self, entity, **kwargs):
        return []


async def _connected(client):
    return None


@pytest.mark.asyncio
async def test_get_contact_chats_finds_direct_chat_by_username(monkeypatch):
    """Issue #297: username lookup must match the dialog via the resolved contact id."""
    alice = _alice()
    client = FakeContactsClient(unread_by_user_id={999: 2})

    async def fake_resolve(contact_id, cl):
        return alice

    monkeypatch.setattr(contacts, "get_client", lambda account=None: client)
    monkeypatch.setattr(contacts, "resolve_entity", fake_resolve)

    result = await contacts.get_contact_chats(contact_id="@alice_smith")
    data = json.loads(result)

    assert data["results"][0]["chat_id"] == 999
    assert data["results"][0]["type"] == "Private"
    assert data["results"][0]["unread"] == 2
    assert data["contact_id"] == "@alice_smith"
    assert client.peer_dialog_requests == [[999]]


@pytest.mark.asyncio
async def test_get_contact_chats_by_numeric_id_still_works(monkeypatch):
    """Numeric lookup keeps working and must not report a duplicate direct chat."""
    alice = _alice()
    client = FakeContactsClient(unread_by_user_id={999: 0})

    async def fake_resolve(contact_id, cl):
        return alice

    monkeypatch.setattr(contacts, "get_client", lambda account=None: client)
    monkeypatch.setattr(contacts, "resolve_entity", fake_resolve)

    result = await contacts.get_contact_chats(contact_id=999)
    data = json.loads(result)

    assert len(data["results"]) == 1
    assert data["results"][0]["chat_id"] == 999
    assert data["results"][0]["type"] == "Private"
    assert "unread" not in data["results"][0]


@pytest.mark.asyncio
async def test_get_direct_chat_by_contact_requests_only_matching_contacts(monkeypatch):
    stephan = User(id=101, first_name="Stephan", last_name="Leiser", access_hash=1)
    stefanie = User(id=202, first_name="Stefanie", last_name="Leiser", access_hash=2)
    bob = User(id=303, first_name="Bob", access_hash=3)
    client = FakeContactsClient(
        contacts=[stephan, stefanie, bob],
        unread_by_user_id={101: 4, 303: 1},
    )
    monkeypatch.setattr(contacts, "get_client", lambda account=None: client)
    monkeypatch.setattr(contacts, "ensure_connected", _connected)

    result = await contacts.get_direct_chat_by_contact(contact_query="leiser", account=None)
    data = json.loads(result)

    assert client.peer_dialog_requests == [[101, 202]]
    assert data["results"] == [{"chat_id": 101, "contact": "Stephan Leiser", "unread": 4}]


@pytest.mark.asyncio
async def test_get_direct_chat_by_contact_batches_peer_dialog_requests(monkeypatch):
    people = [
        User(id=user_id, first_name="Common", access_hash=user_id)
        for user_id in range(1, contacts.PEER_DIALOGS_BATCH_SIZE + 2)
    ]
    client = FakeContactsClient(contacts=people, unread_by_user_id={1: 0, len(people): 0})
    monkeypatch.setattr(contacts, "get_client", lambda account=None: client)
    monkeypatch.setattr(contacts, "ensure_connected", _connected)

    data = json.loads(await contacts.get_direct_chat_by_contact(contact_query="common"))

    assert [len(batch) for batch in client.peer_dialog_requests] == [
        contacts.PEER_DIALOGS_BATCH_SIZE,
        1,
    ]
    assert [r["chat_id"] for r in data["results"]] == [1, len(people)]
