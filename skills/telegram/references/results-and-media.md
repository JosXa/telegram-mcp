# Results, identity and media roots

## Decode before interpreting

Executor can return one call outcome object or an array under `execution.value`. Require `status: completed`, `execution.ok`, the matching tool outcome's `ok`, and a successful MCP/application result. Prefer structured payloads; otherwise parse MCP `content` text blocks as JSON when applicable. Application `result` can itself be serialized JSON. Unwrap `content` only when it is an array of MCP blocks; a message's plain-string content is application data. Treat errors such as `Path is outside allowed roots.` as failures even when the outer transport says `ok:true` or `isError:false`. Unexpected shapes and truncated results are not empty chats.

Filter row arrays as objects, not by splitting one-line JSON on newlines. For plain-text message lists, project only relevant incoming metadata/media/text. Redact credentials, authentication links and unrelated correspondence before returning excerpts; broad terms such as `token` can match old credentials. A small result limit or text truncation is not a privacy filter. Reduce large results inside Executor `execute` before its output boundary.

## Resolve missing media

An `[empty]` body can hold an image, sticker or voice note. Correlate exact sender, timestamp, original message/reply/topic, album membership and adjacent request text within a bounded slice. Do not choose the newest cached file blindly. An owner user ID resolves Saved Messages in an account integration; resolve the bot conversation separately. Reuse a supplied accessible original rather than rediscovering or downloading it again.

Read recent messages instead of trusting a chat summary's stale last-message field. Inspect media metadata to distinguish static WebP, animated TGS, video WebM, audio/voice and documents. Preserve the actual extension and original bytes. A filename or emoji is not visual evidence; inspect pixels/animation through its ending when content interpretation is needed.

## Roots and host boundaries

Paths belong to the integration's host, not necessarily the agent's machine. Inspect the active server's non-secret root arguments rather than assuming a local wrapper and Executor share roots. When an optional destination is outside allowed roots, omit it and use the documented default; read the returned absolute path and access that exact file on its actual host. Keep the roots guard, never broaden access or make privileged copies merely for one attachment.

MCP client Roots can replace wrapper CLI roots and select an unwritable directory. Diagnose that effective root rather than concluding all downloads are broken. A direct runtime workaround is only appropriate through an already-authorised configured environment/session and within the same access scope; do not bypass a security boundary or start competing clients blindly. Resolve entities lazily if startup dialog-cache warming produces flood waits, and disconnect diagnostic clients cleanly.

Executor reporting this app under `unavailableApps` or failing its transport does not establish expired Telegram authentication. Inspect gateway/server state before requesting fresh credentials; do not assert parallel-session locking without logs.
