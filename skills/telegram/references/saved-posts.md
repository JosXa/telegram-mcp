# Saved mementos and reference roundups

A short-form memento request calls for a self-contained definition plus its memorable example or punchline, not a full conversation forward or a new task. Resolve the requested collection, post once, then read the latest matching message when the sender returns generic success. Retain exact text and message ID; return a short saved-post link rather than repeating the note.

For a reference roundup, group by purpose, link original sources and saved posts, and distinguish installed tools from researched candidates. Do not pin an uncertain target: recover the exact message ID, perform only the requested pin, then read that exact message again. Preserve existing pins and never resend the roundup because its receipt omitted an ID.

If chat summaries omit pin state, use an authorised exact-message read that exposes it. In a configured Telethon runtime, `await client.get_messages(entity, ids=message_id)` exposes `pinned`; use the integration's existing account/session, not a guessed new credential source. Inspect the active tool schema and access boundary first. A missing summary field proves neither pinned nor unpinned state.
