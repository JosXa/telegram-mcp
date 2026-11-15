# Media implementation and review

Inspect repository instructions, current code and working-tree changes before editing. Preserve other contributors' changes. Check unit-level validation, allowed-root/path security reuse and actual Telethon call shape; run adjacent startup/install guards when touched. Tool discovery is not evidence that a new operation works live.

Keep single-file sending backward-compatible when adding albums: a list of paths can select album mode in `send_file`, while `send_album` remains a discoverable convenience where implemented. Validate the list and every readable allowed-root path before connection or sending. Telegram media groups contain 2–10 items. The Telethon operation is `client.send_file(entity, [path1, path2, ...], caption=...)`; inspect current tool schemas rather than assuming an extension has shipped.

Delivery-semantics changes require a separately authorised sparse live probe in a confirmed owner-controlled private venue, typically Saved Messages (`chat_id='me'`) with harmless fixtures. Permission to migrate documentation, deploy or read skills does not authorise a test send. Use scratch fixtures under an allowed root, record actual media/message metadata and disconnect clients cleanly. Do not treat generic upload logs as exact-message readback. Preserve receipt evidence before processing later batches.

A `.mp4` extension alone does not establish recipient compatibility; inspect codecs and prefer H.264/AAC when conversion is needed. Keep downloader service repair separate from Telegram transport diagnosis and never infer cleanup/deletion approval from an unanswered question.

For PR work, read issue comments, inline review comments and formal reviews separately. Verify the PR's actual head after pushing and include relevant command/results in the reviewer response when asked; a local branch ahead/behind does not establish the remote PR head. Diagnose environment ownership rather than changing checkout ownership or installing a duplicate toolchain. Use only an available authorised execution identity and never log credentials.
