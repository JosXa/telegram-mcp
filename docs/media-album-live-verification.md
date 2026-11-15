# Telegram MCP media album live verification

Use this reference when changing Telegram MCP media upload behavior, especially `send_file` / `send_album`.

## Durable lessons

- Telegram albums/media groups are sent through Telethon by calling `client.send_file(entity, [path1, path2, ...], caption=...)`.
- Executor's Telegram server may allow only `/home/joscha/Pictures/generated`, even when the Hermes-local wrapper allows `/tmp`. A successful Executor envelope containing `Path is outside allowed roots.` is an application failure, not delivery. Inspect the active process's non-secret root arguments; do not change guards or attempt privileged copies when the directory is unwritable. For an authorised album send, the native bot is a clean alternative: import `hermes_cli.send_cmd._load_hermes_env`, load credentials privately, use `telegram.Bot.send_media_group`, preserve the origin chat/topic, and save returned message IDs/media_group_id after each batch before continuing. Never print the bot token or exception URLs.
- Keep the existing single-file API backward-compatible; a practical shape is:
  - `send_file(chat_id, file_path: str | list[str], caption=...)`
  - list input delegates to album mode
  - explicit `send_album(chat_id, file_paths: list[str], caption=...)` can remain as a discoverable convenience tool
- Validate album inputs before connecting/sending:
  - `file_paths` must be a list for `send_album`
  - Telegram media groups require 2–10 items
  - reuse the existing readable-path / allowed-roots helper for every item
- Use `chat_id='me'` to verify safely against Telegram Saved Messages.
- Set `SERVER_ALLOWED_ROOTS` to a temp fixture directory for direct function-level live probes.

## Minimal live probe shape

```python
import asyncio
from pathlib import Path
from telegram_mcp import runtime
from telegram_mcp.tools import media

async def main():
    root = Path('/tmp/telegram-mcp-album-test').resolve()
    runtime.SERVER_ALLOWED_ROOTS = [root]
    media.SERVER_ALLOWED_ROOTS = [root]
    result = await media.send_album(
        'me',
        [str(root / 'album-test-1.jpg'), str(root / 'album-test-2.jpg')],
        caption='telegram-mcp send_album live verification — Saved Messages',
    )
    print(result)
    for client in list(runtime.clients.values()):
        await client.disconnect()

asyncio.run(main())
```

Expected success text from the tool: `Album sent to chat me with 2 files.`

## Fixture images

ImageMagick is sufficient for tiny JPEG fixtures:

```bash
mkdir -p /tmp/telegram-mcp-album-test
convert -size 320x220 xc:'#0f172a' -gravity center -pointsize 28 -fill '#67e8f9' \
  -annotate 0 'telegram-mcp\nalbum test 1' /tmp/telegram-mcp-album-test/album-test-1.jpg
convert -size 320x220 xc:'#172554' -gravity center -pointsize 28 -fill '#facc15' \
  -annotate 0 'telegram-mcp\nalbum test 2' /tmp/telegram-mcp-album-test/album-test-2.jpg
```

## Running in Joscha's local checkout

For `/projects/telegram-mcp` worktrees, the checkout may be owned by the normal `joscha` user. Run project tests/live probes under that user when file permissions demand it. If using `su`, force bash because `joscha`'s login shell may be Nushell and `&&` syntax will fail:

```bash
su -s /usr/bin/bash joscha -c 'cd /projects/telegram-mcp.worktrees/<branch> && uv run pytest tests/test_media_album.py tests/test_install_guard.py -q'
```

Do not record or echo passwords in scripts or logs.
