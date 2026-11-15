# Preserve original voice and media

“Forward this unchanged” preserves the medium and original bytes. A voice message may enter model context only as an automatic transcript; inspect its original message/media before choosing a payload. Never substitute transcript text or synthesised speech for the recording.

1. Prefer the original message/reply ID. Confirm sender, chat, topic and media type before downloading or forwarding.
2. Reuse an accessible original. If only agent-side cached media exists, correlate its ingress/transcription records to the corresponding turn and transcript fragment; file modification time alone cannot distinguish the payload from a later spoken forwarding instruction.
3. Check readability, byte size, media type, duration where useful and SHA256 when transferring between hosts/couriers. Avoid re-encoding an unchanged payload. Ask which recording only when accessible originals leave a genuine ambiguity; request a resend only after recovery paths are exhausted.
4. A spelling correction affects a separate explanation, not unchanged audio. Keep any requested translation or English explanation separate from the payload.
5. An explicit request for missing audio after a text-only response authorises one corrective media delivery, not another text copy.
6. A courier handoff must attach the original and request actual voice/media delivery. Match checksums after copying and retain recipient/chat, method/media type, message ID, tool success and file identity. Bus admission is not Telegram delivery; distinguish courier-reported evidence from independent readback.
7. Once delivery is reconciled, do not resend on provider retry/timeout or agent status chatter. Keep transient IDs and cache paths in private task evidence, not reusable skill text.
