# Rebuild Tree Ring for A0 Lite

The Apple Silicon CLI in `bin/darwin-arm64/tree-ring` is built from
[Tree Ring Memory v0.15.18](https://github.com/TerminallyLazy/Tree-Ring-Memory/tree/v0.15.18).
Its SHA-256 digest is in `bin/SHA256SUMS`. The source release includes the
A0 Lite adapter, the lifecycle planner and the local embedding code. The
plugin uses that source directly.

## Build for this machine

Start in the root of this plugin. Use stable Rust, Cargo, Python 3 and a C
compiler. macOS also needs the Apple command line tools and SDK. Build on the
target OS and CPU. Toolchains can produce different executable hashes.

```sh
set -eu
plugin=$PWD
work=$(mktemp -d)
git clone --quiet --depth 1 --branch v0.15.18 \
  https://github.com/TerminallyLazy/Tree-Ring-Memory.git "$work/source"
cd "$work/source"
test "$(git rev-parse HEAD)" = ce54b040748427509064b8a03e4b2533999cfe6d
cmp "$plugin/plugin.json" plugin.json
cmp "$plugin/extensions/tree_ring.py" extensions/tree_ring.py
cmp "$plugin/skills/tree-ring-memory/SKILL.md" skills/tree-ring-memory/SKILL.md
cmp "$plugin/README.md" docs/integrations/a0lite.md
cmp "$plugin/runtime/package-a0lite.py" scripts/package-a0lite.py
cmp "$plugin/scripts/probe-a0lite.py" scripts/probe-a0lite.py
cargo test --workspace --locked
python3 scripts/package-a0lite.py
(cd dist && shasum -a 256 -c *.zip.sha256)
```

The offline ZIP is in `$work/source/dist` and the executable is in
`$work/source/target/a0lite/release`. Follow the [installation instructions](../README.md).
The private stores require the bundled CLI. Only a trusted checkout with an
explicit binding may fall back to another local CLI.

## Test with A0 Lite

Run the host probe in the build checkout. Set `app` to the installed host.

```sh
app="$HOME/.a0lite/app"
env -u A0LITE_SESSION "$app/.venv/bin/python" -IB "$plugin/scripts/probe-a0lite.py" \
  "$app/a0lite" dist/tree-ring-memory-a0lite-*.zip
```

The probe unpacks the ZIP under a temporary home, uses the real A0 Lite turn
loop and supplies scripted model replies. It checks private and checkout
stores, isolation, trust, correction, startup receipts, pruning, source
preservation, expiry and plugin disablement. No provider credentials are used.
