# Executor packaged skill ownership

`skills/telegram/` is the reusable Telegram account runbook. Its complete UTF-8 file tree belongs in the existing Telegram Executor app source beside `index.ts` and `package.json`. The app factory must omit an explicit `skills` override so Executor loads packaged `skills/<name>/SKILL.md` and its text resources by default. Neither Python package data nor MCP resource registration packages an Executor app skill.

Discover the authoritative contract through the Executor app's `executor` and `app-authoring` skills, then the latter's `tools.md` at its returned version/revision. The MCP `skills` API lists with `{app:"telegram"}`, reads the root with `{app:"telegram",name:"telegram"}`, and reads each listed resource using `file` plus the root's `version` and `revision`.

## Narrow app-source update

Read the existing app's authoring metadata, working revision and complete file list. Preserve all existing files and gateway configuration without printing token-bearing source. Inspect active workflows before a deployment. Commit the complete augmented file list with an optimistic `expected` revision; require zero unexpected removals. Read the immutable commit, deploy that exact commit to the existing app identity, then read back the skill root, every listed reference and the deployed source. Compare exact content/hashes. No Telegram messages or account mutations are needed to exercise this discovery path, and a source-only app deployment needs no shared gateway restart.

Keep a private pre-change source backup outside the live skill trees. Never commit generated token-bearing app wrappers into this repository. Reusable specialist content belongs in its existing skill: sticker interpretation/runtime download recovery in `telegram-stickers`; private-history research, drafts, voice review and downloader/video catalogues in `personal-messaging-operations`. Hermes `telegram-mcp` is only the runtime routing adapter.

## Generated-wrapper deployment boundary

Inspect the installation's integration sync implementation before forcing a reload. A generator that emits only `index.ts` and `package.json` drops packaged skills on a forced redeploy, even if a manual app Git commit currently serves them correctly. Ordinary unchanged-source sync may skip that app; this does not establish reload durability.

The durable generator must include the integration source's complete `skills/` text tree in its generated app file map, before hashing and deploying. Preserve its existing gateway URL, approvals, app identity and other sources. Keep dotfiles changes in their actual managed source and apply them through the owner's deployment mechanism. If the current execution identity cannot write that source or apply it on the runner, report the exact boundary; do not force a reload that would remove the working packaged skill, widen sudo access or invent a second registry/app as a workaround.
