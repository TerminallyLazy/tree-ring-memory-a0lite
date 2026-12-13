# Tree Ring Memory for Agent Zero Lite

This native plugin targets [A0 Lite](https://github.com/agent0ai/a0lite) 0.10.1
and the Tree Ring CLI with the `a0lite` adapter (0.15.15 in this build).
It is independent of Agent Zero's `tree_ring_memory` plugin, Codex hooks and
your selected model provider. No MCP server, Python packages or background
recorder are required.

## Install from GitHub

In A0 Lite, review and install the plugin, then reload:

```text
/plugins check TerminallyLazy/tree-ring-memory-a0lite
/plugins install TerminallyLazy/tree-ring-memory-a0lite
/reload
```

For a fixed revision use `TerminallyLazy/tree-ring-memory-a0lite@v0.1.0`.
The plugin ID after installation is `terminallylazy/tree_ring_memory`.
No changes to A0 Lite or its provider plugins are needed.

**Apple Silicon Mac:** the GitHub plugin includes its matching executable in
`bin/darwin-arm64/tree-ring`. On other systems provide an A0 Lite-capable
`tree-ring` in `.tree-ring/bin/` or on PATH. The upstream 0.15.14 CLI lacks
this adapter. See the [runtime build instructions](https://github.com/TerminallyLazy/tree-ring-memory-a0lite/tree/main/runtime)
for a source build. No dependencies are downloaded at plugin startup.

## Alternative: install the offline build

Download the [ZIP and SHA-256 checksum](https://github.com/TerminallyLazy/tree-ring-memory-a0lite/releases/latest).
Use the ZIP for your operating system and CPU. From the directory containing
one ZIP and its checksum, verify it and extract it into the **plugins** folder:

```sh
shasum -a 256 -c tree-ring-memory-a0lite-*.zip.sha256
unzip -n tree-ring-memory-a0lite-*.zip -d "$HOME/.a0lite/config/.a0lite/plugins"
```

For a custom A0 Lite home use its `config/.a0lite/plugins` instead. `-n` does
not overwrite an existing install; move an older `terminallylazy/tree_ring_memory`
folder aside before upgrading. The ZIP includes its own CLI at
`terminallylazy/tree_ring_memory/bin/tree-ring`. It does not replace a CLI on
PATH. Use this included binary for the commands below if your installed version
is older. Do not mix GitHub and ZIP installs in the same plugin folder.

## Opt in per checkout

1. Start from the intended project root, not home or a plugin folder. If
   `.tree-ring` doesn't exist, review `tree-ring init --dry-run` before running
   `tree-ring init`. Init can publish other detected harness bridges. It never
   enables this plugin. Existing initialized projects do not need another init.
2. Start A0 Lite in that project or use `/cwd` to move there. `/reload` after
   installing. Check `/plugins` for `terminallylazy/tree_ring_memory`.
   Review the root's `AGENTS.md` and `.a0lite` before granting trust. If neither
   exists, create an empty `.a0lite/` there so A0 Lite can ask. An untrusted
   project cannot supply memory. Trust also permits project code to run.
3. Run `/tree-ring enable` once (or `tree-ring integrations enable-plugin
   --harness a0lite` from a shell, optionally with `--dry-run`). It creates only
   `.tree-ring/activation/a0lite-plugin.json`, not an instruction file, and
   preserves the base activation manifest, other hooks and existing memories.
4. Start a new chat and send a message. `/tree-ring status` or `tree-ring
   integrations status --verbose` shows the last verified receipt. A count of
   zero means recall ran but found no safe match. A receipt does not prove a
   model relied on the results. `/tree-ring recall <short phrase>` displays a
   focused search to the operator without creating startup proof.

A first turn after opening or resuming a chat attaches a bounded brief as data,
not system instructions. The host supplies the chat fingerprint, agent profile
`a0lite` and one checkpoint per turn. The model can call `tree_ring_recall`
for a focused search and `tree_ring_capture` for **zero to three** short,
normal-sensitivity facts per turn. Writes are agent-scoped and retry-safe by
slot. A new chat in the same checkout can see them. Other workers' agent notes
are not shared. Project-scoped records are shared by design. To test, have the
agent save a harmless project decision; ask about it in a fresh chat. Verify
both the answer and the receipt. Replace outdated decisions with a reviewed
same-scope correction using `tree-ring supersede OLD_ID NEW_ID`.

Tree Ring receives no transcript, prompts, provider credentials or tool logs.
The selected model provider and A0 Lite chat history **do** receive the brief,
tool calls and results. Use only safe phrases and facts. A0 Lite may retain
old messages when switching folders or disabling plugins: start a fresh chat
for a different project or to remove prior context. No store is auto-created,
and lookup stops at a Git checkout boundary, including a linked worktree.

To pause the plugin use `/plugins off terminallylazy/tree_ring_memory` then
`/reload`. To withdraw just this project's binding, close its sessions and move
only `.tree-ring/activation/a0lite-plugin.json` out of the checkout. Do not
delete the database. A previously issued receipt is historical evidence, not
a live check of whether A0 Lite still has the plugin enabled.
