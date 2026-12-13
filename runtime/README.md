# Rebuild the Tree Ring runtime

The plugin includes a native CLI for Apple Silicon macOS. `bin/SHA256SUMS`
records its digest. No provider packages or changes to A0 Lite are needed.

The Rust changes in `a0lite.patch` are relative to the public
[Tree Ring Memory v0.15.14 commit](https://github.com/TerminallyLazy/Tree-Ring-Memory/tree/e1811b4093456e8db09df31e78390e8189046d44).
The patched build identifies itself as `0.15.15`. This is a plugin build,
not a claim that a separate upstream CLI release has been published. The
patch includes the adapter, validated event dispatch and acceptance tests.

## Build for this machine

Start in the root of a clone of this plugin. Use a **new** checkout of
Tree Ring Memory, not an existing workspace containing local changes. You
need Git, stable Rust/Cargo, a C compiler and Python 3. The build uses the
locked Cargo dependencies and creates no project memory or host configuration.

```sh
set -eu
plugin=$PWD
work=$(mktemp -d)
git clone --quiet --depth 1 --branch v0.15.14 \
  https://github.com/TerminallyLazy/Tree-Ring-Memory.git "$work/source"
cd "$work/source"
test "$(git rev-parse HEAD)" = e1811b4093456e8db09df31e78390e8189046d44
git apply --check "$plugin/runtime/a0lite.patch"
git apply "$plugin/runtime/a0lite.patch"
cp "$plugin/plugin.json" .
mkdir -p extensions
cp "$plugin/extensions/tree_ring.py" extensions/
cp "$plugin/skills/tree-ring-memory/SKILL.md" skills/tree-ring-memory/
cp "$plugin/README.md" docs/integrations/a0lite.md
cp "$plugin/runtime/package-a0lite.py" scripts/
cargo test -p tree-ring-memory-cli --locked --test harness_activation_acceptance
python3 scripts/package-a0lite.py
(cd dist && shasum -a 256 -c *.zip.sha256)
```

The resulting offline ZIP is in `$work/source/dist` and the executable is
`$work/source/target/a0lite/release/tree-ring`. Install the ZIP using the
[plugin instructions](../README.md). Private global and per-project stores
require a matching bundled CLI. A trusted checkout with an explicit binding
can also use `.tree-ring/bin/tree-ring` when no bundled runtime is available.
Build on the target OS and CPU. Independent compilers and linkers can produce
different executable hashes.

## Test with A0 Lite

From the build checkout, where `app` points at your installation or checkout:

```sh
app="$HOME/.a0lite/app"
"$app/.venv/bin/python" -IB "$plugin/scripts/probe-a0lite.py" \
  "$app/a0lite" dist/tree-ring-memory-a0lite-*.zip
```

The probe unpacks the ZIP in an isolated home and runs real A0 Lite turns
with scripted model replies. It checks global preferences, private project
memory, checkout opt-in, startup receipts, trust, cross-chat recall, correction,
isolation and disablement. No live provider is used.
