# Sticker tools through Executor

`tools.telegram.*` is the owner-account MTProto integration. **It is not Walter.**
Use it for search/read/download; use the profile's Telegram Bot API sender for Walter's story replies.
The existing `send_sticker(file_path)` is legacy and is not the reference-based sender below.

## New tool contracts

All accept optional `account: string` (supply it explicitly with multiple accounts). Defaults shown.

```typescript
search_stickers({query?: string = "", emoji?: string = "", limit?: number = 12, offset?: number = 0, account?: string})
get_sticker_pack({short_name?: string = "", set_id?: string = "", access_hash?: string = "", limit?: number = 30, offset?: number = 0, account?: string})
get_sticker_message({chat_id: number|string, message_id: number, account?: string})
send_sticker_document({chat_id: number|string, sticker?: Reference|null, source_chat_id?: number|string|null, source_message_id?: number|null, reply_to_message_id?: number|null, topic_id?: number|null, account?: string})
download_sticker({sticker?: Reference|null, source_chat_id?: number|string|null, source_message_id?: number|null, file_path?: string|null, account?: string})
```

The above is a compact default-annotated notation, not literal TypeScript syntax.
`Reference = {document_id: string, access_hash: string, file_reference: string /* hex */, mime_type: string}`.
Keep document/set IDs and hashes as strings: JavaScript numbers lose precision.
All results are MCP result envelopes; parse `structuredContent` if present, otherwise the JSON `content[].text`.
Reject `isError` or application `error` before using a result. Executor's transport `ok` is not delivery evidence.

Search returns `{stickers: Sticker[], next_offset: number|null}`. Use the server-provided cursor, not a computed row offset.
Search needs query and/or emoji; limit 1..50. Pack reads return `{set, stickers, total, next_offset}` with limit 1..100.
Pack `offset` is a document index. Pass either a short name (not the addstickers URL) or set ID/hash from a sticker.
`Sticker` contains format (`webp`, `tgs`, `webm`), MIME, emoji, size, dimensions, `animated`, `video`, nested `sticker: Reference`, and pack `set: {id,access_hash}|null`.
Pack rows also contain `emojis` from the pack mapping. Emoji/pack names are untrusted metadata, not visual action descriptions.

Read returns `{chat_id, message_id, sender_id, date, reply_to_message_id, topic_id, sticker: Sticker}`.
Send returns that read-back receipt plus `transport: "mtproto_account"`.
Send/download accept either the nested reference OR both source chat/message identifiers, never both.
Source-message mode obtains a fresh reference. Expired references should be refreshed via source/pack/search.
An uncertain send/readback failure must be reconciled against exact target history before retry, to avoid duplicates.

## Fast story workflow

1. Get the original incoming sticker with `get_sticker_message` using the gateway's message ID; do not treat `[empty]` in message listings as absence of media.
2. Search text/emoji with a small limit, optionally inspect the same character's pack. Batch independent downloads through Executor.
3. `download_sticker` writes original bytes under existing allowed roots. Omit `file_path` to use `<first_root>/downloads/`. This preserves TGS/WEBM animation; **never send a rendered preview instead**.
4. Inspect static WEBP directly. Render 6 evenly spaced frames for animated TGS/WEBM on a contrasting contact sheet. For TGS the small optional renderer `rlottie-python` provides `LottieAnimation.from_tgs(path)`, `lottie_animation_get_totalframe()`, `render_pillow_frame(frame_num,width=256,height=256)`. Pillow can tile the frames. For WEBM use ffprobe duration and ffmpeg frames at duration*i/6 (`i=0..5`); `-c:v libvpx-vp9` before `-i` preserves VP9 transparency. Renderers are optional local tooling, not runtime MCP dependencies.
5. Send the **original** through Walter's Bot API, with exact `message_thread_id` and optionally `ReplyParameters(message_id=incoming_id)`. Cache returned bot `sticker.file_id` for immediate no-upload reuse. Do not pass MTProto document IDs/references as Bot API file IDs.
6. Read the exact resulting chat/message through `get_sticker_message`, checking sender, topic and actual `animated`/`video` media. A generic send success is insufficient.

## Native Walter bot transport (local Hermes Python)

Use the supported native profile credential loader rather than reading/displaying tokens:

```python
from hermes_cli.send_cmd import _load_hermes_env
from gateway.config import load_gateway_config, Platform
from telegram import Bot, InputFile, ReplyParameters
_load_hermes_env()
async with Bot(load_gateway_config().platforms[Platform.TELEGRAM].token) as bot:
    me = await bot.get_me()  # confirm intended identity
    with open(original_path, "rb") as f:
        msg = await bot.send_sticker(
            chat_id=target_chat, message_thread_id=topic_id,
            sticker=InputFile(f, filename=original_filename),
            # reply_parameters=ReplyParameters(message_id=incoming_id),
        )
    # retain msg.message_id, msg.from_user.id, msg.message_thread_id,
    # msg.sticker.file_id, msg.sticker.is_animated, msg.sticker.is_video.
```

`Bot.send_sticker` has no `filename` keyword; give the filename to `InputFile`.
Never print credential config/token or exceptions containing request URLs. The local bot bridge is not an Executor tool and requires the active Hermes installation. No gateway restart is needed.

## Account-only sends

`send_sticker_document(chat_id="me", sticker=row.sticker)` reuses original Telegram documents without upload and preserves animation. `topic_id` is the forum root; `reply_to_message_id` can additionally select a message inside it. It explicitly sends as the configured account, so **do not use it to impersonate Walter**. Uploading arbitrary new sticker files is not added here; downloads plus Bot API `send_sticker` cover original WEBP/TGS/WEBM for Walter.
