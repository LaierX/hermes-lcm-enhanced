<p align="center">
  <img src="banner.png" alt="HERMES-LCM" width="800">
</p>

[![CI](https://github.com/LaierX/hermes-lcm-enhanced/actions/workflows/ci.yml/badge.svg)](https://github.com/LaierX/hermes-lcm-enhanced/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/LaierX/hermes-lcm-enhanced)](https://github.com/LaierX/hermes-lcm-enhanced/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**hermes-lcm-enhanced** is a fused lossless-context plugin for [Hermes Agent](https://github.com/NousResearch/hermes-agent).

> Bounded context, unbounded memory. Nothing is ever lost.

It combines the upstream `hermes-lcm` architecture with the extra hardening and ergonomics carried over from `lossless-claw-enhanced`.
The core idea still comes from the [LCM paper](https://papers.voltropy.com/LCM) by Ehrlich & Blackman (Voltropy PBC, Feb 2026).

## References

This repository is a fusion built from two codebases:

- [stephenschoettler/hermes-lcm](https://github.com/stephenschoettler/hermes-lcm) — base Hermes LCM architecture and plugin/runtime shape
- [win4r/lossless-claw-enhanced](https://github.com/win4r/lossless-claw-enhanced) — enhancement source for the extra hardening and ergonomics merged here

The runtime plugin names remain the same (`hermes-lcm` and `lcm`), but the public repo is maintained as `hermes-lcm-enhanced`.

---

## The Problem

When context fills up, agents replace your conversation with a flat lossy summary.
Details get lost. The model confidently misremembers. No way to go back.

<p align="center">
  <img src="docs/standard_compression.png" alt="Standard compression" width="700">
</p>

## The Fix

Every message persisted. Hierarchical DAG summaries. Agent tools to drill back
into anything that was compacted.

<p align="center">
  <img src="docs/lcm_compression.png" alt="LCM compression" width="700">
</p>

<p align="center">
  <img src="docs/architecture.png" alt="Architecture" width="700">
</p>

## Why hermes-lcm-enhanced

`hermes-lcm-enhanced` keeps the Hermes LCM core while folding in the practical hardening that was merged during enhancement work.
It is still a lightweight standalone plugin, but the focus is broader than the base LCM docs: better real-chat hygiene, multilingual token handling, safer structured content, and a clearer install path for Hermes users.

## What hermes-lcm-enhanced includes

### Base LCM capabilities

- **Immutable-first storage** — every message is persisted in SQLite, with only narrow opt-in GC tombstones for already-externalized summarized tool results
- **Hierarchical summary DAG** — compaction across depth levels so older context stays recoverable instead of disappearing into a flat summary
- **Lossless retrieval tools** — `lcm_grep`, `lcm_describe`, `lcm_expand`, and `lcm_expand_query` for structured drill-down and synthesis
- **Source/session filtering** — precise recall control for the active session, older sessions, or source-limited retrieval
- **Large-output handling** — opt-in externalization for oversized tool results, with later inspection through `externalized_ref`
- **Optional transcript GC** — already-externalized tool-result rows can be rewritten into compact placeholders instead of being kept inline forever
- **Profile-scoped installs** — each Hermes profile can keep its own isolated LCM store and plugin checkout

### Enhancements merged into this repo

- **Current-turn search** — live messages are ingested before tool execution, so the current turn can be searched immediately
- **Assistant error hygiene** — empty or aborted assistant stubs are skipped before storage, while partial error content is preserved
- **Multilingual token fallback** — CJK-aware token estimation stays closer to real tokenizer output when `tiktoken` is unavailable
- **Structured content safety** — nested or block-based message content is normalized more reliably before storage and counting

## LCM vs built-in compression

The important distinction is **not** "Hermes built-in compression is bad and LCM is good." They solve different layers.

Hermes core still persists original conversation history to `state.db` before built-in compression rewrites the active prompt window. That means the host can keep broader history, while the live context window can still lose detail under pressure.

`hermes-lcm-enhanced` fills the plugin-side gap:

- it keeps a plugin-local immutable store and summary DAG for lossless drill-down inside the active session
- it gives the agent direct recall paths via `lcm_grep`, `lcm_describe`, `lcm_expand`, and `lcm_expand_query`
- it reduces the need to fall back to host-level cross-session search just to recover details from a compacted conversation
- it adds hygiene and counting improvements that make the plugin behave better in real chats, especially with messy assistant errors, structured payloads, and multilingual text

So the practical comparison is:

- **Built-in compression** — preserves host history, but can still shrink the live prompt window into something lossy
- **hermes-lcm-enhanced** — keeps a direct, recoverable, plugin-local path for the session details that matter most to the agent

That is why this repo should be described as a fused Hermes LCM plugin, not as a copy of the base compression system.

## Requirements

- Hermes Agent with the **pluggable context engine slot** ([PR #7464](https://github.com/NousResearch/hermes-agent/pull/7464))
- Python 3.11+
- No additional dependencies (uses Hermes auxiliary LLM for summarization)

## Install

Canonical install path: clone `hermes-lcm` as a **general user plugin**.

```bash
git clone https://github.com/LaierX/hermes-lcm-enhanced \
  ~/.hermes/plugins/hermes-lcm
```

For a profile-specific install:

```bash
git clone https://github.com/LaierX/hermes-lcm-enhanced \
  ~/.hermes/profiles/myprofile/plugins/hermes-lcm
```

Or, from an existing checkout, install a symlink with the helper script:

```bash
./scripts/install.sh
# Optional profile-aware install:
HERMES_PROFILE=myprofile ./scripts/install.sh
```

## Activation

This install path uses **two names**:

- plugin manifest name: `hermes-lcm`
- runtime context engine name: `lcm`

Your config must include both:

```yaml
plugins:
  enabled:
    - hermes-lcm

context:
  engine: lcm
```

Why both matter:

- `plugins.enabled` loads the standalone plugin from `~/.hermes/plugins/hermes-lcm`
- `context.engine: lcm` selects the registered context engine at runtime

## Update

If you cloned directly into the final plugin directory:

```bash
cd ~/.hermes/plugins/hermes-lcm && git pull --ff-only
```

For a profile-specific install:

```bash
cd ~/.hermes/profiles/myprofile/plugins/hermes-lcm && git pull --ff-only
```

If you used the helper scripts from a separate checkout:

```bash
./scripts/update.sh
```

Restart Hermes after updating.

## Verification

Run:

```bash
hermes plugins
```

Expected signals:

- the plugin list includes `hermes-lcm`
- the selected context engine is `lcm`

Typical output looks like:

```
Plugins (1):
  ✓ hermes-lcm v0.7.0 (6 tools)

Provider Plugins:
  Context Engine: lcm
```

At runtime the tool list should include:

- `lcm_grep`
- `lcm_describe`
- `lcm_expand`
- `lcm_expand_query`
- `lcm_status`
- `lcm_doctor`

## Legacy install path

Hermes still supports repo-shipped context engines under `plugins/context_engine/<name>/`, and older `hermes-lcm` installs may still live there.

That path is now a compatibility fallback, not the preferred install model. The standalone general-plugin path above is canonical because it survives Hermes updates cleanly.

If you are migrating an older install, move the checkout and then enable the plugin explicitly:

```bash
mv ~/.hermes/hermes-agent/plugins/context_engine/lcm ~/.hermes/plugins/hermes-lcm
```

Then make sure your config includes:

```yaml
plugins:
  enabled:
    - hermes-lcm

context:
  engine: lcm
```

## Configuration

Environment variables (all optional):

| Variable | Default | Description |
|----------|---------|-------------|
| `LCM_FRESH_TAIL_COUNT` | `64` | Recent messages protected from compaction |
| `LCM_LEAF_CHUNK_TOKENS` | `20000` | Token threshold floor for leaf compaction |
| `LCM_DYNAMIC_LEAF_CHUNK_ENABLED` | `false` | Opt-in dynamic oldest-chunk sizing instead of always compacting the full raw backlog outside the fresh tail |
| `LCM_DYNAMIC_LEAF_CHUNK_MAX` | `50000` | Upper bound for dynamic leaf chunk sizing |
| `LCM_CONTEXT_THRESHOLD` | `0.75` | Fraction of context window triggering compaction |
| `LCM_INCREMENTAL_MAX_DEPTH` | `1` | Max condensation depth (`0` = disabled, `-1` = unlimited) |
| `LCM_CONDENSATION_FANIN` | `4` | Same-depth nodes needed to trigger condensation |
| `LCM_CACHE_FRIENDLY_CONDENSATION_ENABLED` | `false` | Opt-in suppression of low-value follow-on condensation after a leaf pass |
| `LCM_CACHE_FRIENDLY_MIN_DEBT_GROUPS` | `2` | Debt threshold multiplier before cache-friendly gating allows a follow-on condensation pass |
| `LCM_IGNORE_SESSION_PATTERNS` | *(empty)* | Comma-separated glob patterns for sessions to exclude from LCM storage entirely |
| `LCM_STATELESS_SESSION_PATTERNS` | *(empty)* | Comma-separated glob patterns for sessions that stay read-only (`platform:session_id` matching supported) |
| `LCM_LARGE_OUTPUT_EXTERNALIZATION_ENABLED` | `false` | Opt-in externalization of oversized tool-result content into plugin-managed storage |
| `LCM_LARGE_OUTPUT_EXTERNALIZATION_THRESHOLD_CHARS` | `12000` | Character threshold above which tool results are externalized |
| `LCM_LARGE_OUTPUT_EXTERNALIZATION_PATH` | `~/.hermes/lcm-large-outputs` | Override storage directory for externalized payloads |
| `LCM_LARGE_OUTPUT_TRANSCRIPT_GC_ENABLED` | `false` | Opt-in rewrite of already-externalized summarized tool-result transcript rows to compact GC placeholders |
| `LCM_SUMMARY_MODEL` | *(auxiliary)* | Override model for summarization |
| `LCM_EXPANSION_MODEL` | *(summary model / auxiliary)* | Override model for `lcm_expand_query` synthesis |
| `LCM_SUMMARY_TIMEOUT_MS` | `60000` | Timeout for a single model-backed summarization call |
| `LCM_EXPANSION_TIMEOUT_MS` | `120000` | Timeout for `lcm_expand_query` answer synthesis |
| `LCM_DATABASE_PATH` | `~/.hermes/lcm.db` | SQLite database path (auto profile-scoped) |
| `LCM_NEW_SESSION_RETAIN_DEPTH` | `2` | DAG depth retained after `/new` (`-1` = all, `0` = none, `2` = keep d2+) |
| `LCM_ENABLE_SLASH_COMMAND` | `false` | Opt-in registration for `/lcm` gateway slash commands (recommended only for trusted operator contexts) |

The point-8 compaction knobs are intentionally opt-in. `cache_friendly_*` is a plugin-local prompt-stability heuristic, not a claim that Hermes currently passes true prompt-cache metrics into `hermes-lcm`.

### Large tool-output handling

`hermes-lcm` now has a three-step opt-in path for oversized tool results:

1. **9B externalization** — large tool results are written to plugin-managed JSON files instead of being kept inline for compaction prompts
2. **9C retrieval** — those payloads stay inspectable later through `lcm_describe(externalized_ref=...)`, `lcm_expand(externalized_ref=...)`, or expanded summary sources that attach `externalized` metadata
3. **9D transcript GC** — if `LCM_LARGE_OUTPUT_TRANSCRIPT_GC_ENABLED=true`, already-externalized tool-result rows that were successfully summarized can be rewritten to compact GC placeholders instead of keeping the full raw blob inline forever

Important boundaries:
- all of this remains **opt-in**
- transcript GC rewrites only **tool-role** rows that already have a same-session externalized payload
- the row itself is kept (same `store_id`), so summary `source_ids` still resolve cleanly
- pinned messages are skipped
- payload files are **not** deleted by transcript GC; retrieval stays lossless via `externalized_ref`
- transcript GC updates the stored row content and therefore changes raw-message searchability: search should still find summaries / refs, but `lcm_grep` will no longer match the original giant tool blob text after GC

Pattern syntax matches the repository's session pattern engine:
- `*` matches within one colon-delimited segment
- `**` can span across colons

Hermes currently matches each pattern against multiple candidate keys for flexibility:
- raw `session_id`
- `platform`
- `platform:session_id`

That means patterns like `cron:*` can catch Hermes cron sessions today, while plain raw session-id matching still works if you know the exact IDs you want to target.

## Agent Tools

| Tool | Description |
|------|-------------|
| `lcm_grep` | Search raw messages AND summaries for the active/current session. Use this for intra-session recall after compaction; if you intentionally want cross-session LCM store hits, use `session_scope='all'`; otherwise prefer `session_search` for earlier separate sessions. |
| `lcm_describe` | Inspect current-session DAG structure or an `externalized_ref` payload preview without loading full payload content. No node_id/externalized_ref = session overview. |
| `lcm_expand` | Recover original content from a current-session summary node, or open a stored `externalized_ref` payload directly. |
| `lcm_expand_query` | Answer a question from expanded LCM context for the active/current session using either a query or explicit node_ids. For cross-session recall, prefer `session_search` first. |
| `lcm_status` | Quick health overview — compression count, store size, DAG depth distribution, context usage, and active config. |
| `lcm_doctor` | Run diagnostics — database integrity, FTS index sync, orphaned nodes, config validation, context pressure. |

### Retrieval contract: `session_scope` × `source`

`hermes-lcm` treats `session_scope` and `source` as independent filters:

- **`session_scope`** decides which sessions are eligible
- **`source`** decides which content inside those eligible sessions is allowed to match

That contract applies across:

- raw message retrieval
- DAG summary retrieval
- merged outputs like `lcm_grep`
- carry-over/reassigned summary nodes after `/new`

#### Raw messages

- `current` + no `source` → all raw rows in the current session
- `current` + `source='discord'` → only current-session raw rows with source `discord`
- `all` + no `source` → all raw rows across sessions
- `all` + `source='discord'` → all raw rows across sessions with source `discord`

#### DAG summaries

- `current` + no `source` → all summaries eligible in the current session
- `current` + `source='discord'` → only current-session summaries whose descendant raw-message lineage includes `discord`
- `all` + no `source` → all eligible summaries across sessions
- `all` + `source='discord'` → only summaries across sessions whose descendant raw-message lineage includes `discord`

Mixed-source nodes may match more than one `source` filter if their descendant lineage is mixed. Filtering is based on actual descendant lineage, not on whether the surrounding session happens to contain some message from that source.

#### `unknown` source

`unknown` is treated as a real source value, not as a wildcard.

- omitting `source` means **no source filtering**
- `source='unknown'` means only content whose stored source is `unknown`
- legacy blank-source rows are treated as `unknown` for backward compatibility

#### Carry-over semantics

`carry_over_new_session_context()` may reassign retained summary nodes into a new session, but that does **not** erase source lineage.

- session eligibility may change because the node now belongs to the new session
- source eligibility still comes from the node's descendant raw-message lineage

So a carried-over node can be current-session content in the new session while still matching `source='discord'` only if its descendant raw messages include `discord`.

### Tool choice guidance: LCM tools vs `session_search`

When both recall paths are available to the model:

- prefer **LCM tools** for recall inside the active/current conversation, especially when the relevant turns were compacted into summary nodes
- prefer **`session_search`** when the user is asking about an earlier separate conversation, prior work from another session, or broad cross-session history
- if you explicitly want cross-session hits from the LCM store itself, use `lcm_grep(session_scope='all')` deliberately rather than treating it as the default recall path

That split is intentional:

- `hermes-lcm` is strongest at lossless drill-down inside the current session's DAG/store
- `session_search` is the broader Hermes-wide cross-session recall tool
- putting the distinction in the tool-facing docs/schema keeps ACP/API/editor flows from relying only on accidental schema wording when both surfaces are exposed at once

## Gateway Slash Commands

When Hermes host support for plugin slash commands is available, `hermes-lcm` can expose a `/lcm` operator surface for quick diagnostics and safe maintenance prep from chat.

This surface is **disabled by default** and requires `LCM_ENABLE_SLASH_COMMAND=1` (or `true/yes/on`) before registration.

- `/lcm` or `/lcm status` — current session/runtime status
- `/lcm doctor` — SQLite + FTS health checks and store/node totals
- `/lcm doctor clean` — best-effort read-only scan for obvious junk/noise sessions matched from stored session keys
- `/lcm doctor clean apply` — backup-first cleanup for safe pattern-matched junk/noise session candidates
- `/lcm backup` — create a timestamped SQLite backup before any future cleanup workflow

The cleanup path stays intentionally narrow and backup-first; broader retention/prune workflows should still start with diagnostics before any apply/delete step.

## Runtime flow

1. **Ingest** — each message is stored in the local SQLite history before any compaction happens
2. **Compact** — when context pressure rises, older messages outside the fresh tail are summarized into leaf nodes
3. **Condense** — when enough leaf nodes accumulate, they are rolled up into higher-level summaries
4. **Escalate** — long summaries are trimmed through the staged L1 → L2 → L3 path so they always converge
5. **Assemble** — the active prompt uses the system prompt, the best available summaries, and the fresh tail
6. **Retrieve** — the agent can call `lcm_grep`, `lcm_describe`, `lcm_expand`, or `lcm_expand_query` to drill back into compacted history

The enhancement layer mainly affects steps 1 and 6: it makes ingestion safer for messy chat content and makes retrieval more robust across human language and structured payloads.

## Repository layout

```
hermes-lcm-enhanced/
├── plugin.yaml      # manifest
├── __init__.py      # register(ctx) → ctx.register_context_engine()
├── engine.py        # LCMEngine(ContextEngine) — main orchestrator
├── store.py         # immutable SQLite message store (FTS5)
├── dag.py           # summary DAG with depth-aware nodes (FTS5)
├── escalation.py    # L1 → L2 → L3 guaranteed convergence
├── config.py        # LCMConfig + env var overrides
├── command.py       # /lcm slash command handlers for gateway diagnostics
├── tokens.py        # token counting with multilingual fallback heuristics
├── schemas.py       # tool schemas (what the LLM sees)
├── tools.py         # tool handlers (lcm_grep, lcm_describe, lcm_expand, lcm_expand_query)
└── tests/           # standalone pytest coverage
```

**Running tests:**

```bash
pip install pytest
python -m pytest tests/ -v
```

No Hermes Agent checkout required — the test suite includes a lightweight ABC stub so it runs standalone.

## Context engine slot

This repo still targets the **pluggable context engine slot** — the `ContextEngine`
interface in Hermes core that lets the host swap out the compressor behavior.
Configuration still uses `context.engine: lcm`, while the plugin itself is
installed as a standalone checkout under `~/.hermes/plugins/hermes-lcm`.

Compared with the older in-repo layout, this packaging keeps the plugin easier to
update, easier to fork, and easier to keep aligned with the enhancements merged
into `hermes-lcm-enhanced`.

- **PR:** [NousResearch/hermes-agent#7464](https://github.com/NousResearch/hermes-agent/pull/7464) (supersedes [#6126](https://github.com/NousResearch/hermes-agent/pull/6126), [#5700](https://github.com/NousResearch/hermes-agent/pull/5700))
- **Issue:** [NousResearch/hermes-agent#5701](https://github.com/NousResearch/hermes-agent/issues/5701) (closed by #7464)
- **Paper:** [papers.voltropy.com/LCM](https://papers.voltropy.com/LCM)

## Contributing

Issues and PRs welcome. This project has active community contributors and CI runs on every push and PR.

- **Bug fixes** and **correctness improvements** are always top priority
- **New features** should be scoped and backwards-compatible
- **Tests required** — run `python -m pytest tests/ -v` before submitting

See [CONTRIBUTING.md](CONTRIBUTING.md) for issue, branch, validation, and PR guidance.
See the [releases page](https://github.com/LaierX/hermes-lcm-enhanced/releases) for changelogs.

## License

MIT
