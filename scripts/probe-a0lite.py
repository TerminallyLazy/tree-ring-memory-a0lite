#!/usr/bin/env python3
"""Exercise the unpacked ZIP in the real A0 Lite host, replacing only the model with a script."""

import asyncio
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

NAME = "terminallylazy/tree_ring_memory"


async def probe(project: Path, cli: Path) -> None:
    from core import VERSION, commands, extensions, paths, plugins

    extensions.load()
    from extensions import agent, chat, llm, skills, tools

    assert NAME in [p.name for p in plugins.loaded]
    assert commands.find("tree-ring") and "tree-ring-memory" in skills.discover()
    calls = []

    async def scripted(messages, on_text, schemas):
        if not calls:
            return {"role": "assistant", "content": "done"}
        name, args = calls.pop(0)
        assert name in [tool["function"]["name"] for tool in schemas]
        return {"role": "assistant", "content": "", "tool_calls": [
            {"id": "probe", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}
        ]}

    llm.complete = scripted
    chat.new()
    await agent.turn("uninitialized")
    assert not (project / ".tree-ring").exists()
    assert "tree_ring_capture" not in tools.list_tools()

    def tree(*args):
        return subprocess.check_output([cli, *args], cwd=project, text=True)

    tree("init")
    tree("integrations", "enable-plugin", "--harness", "a0lite")
    proofs = project / ".tree-ring/activation/receipts/a0lite"
    await agent.turn("untrusted")
    assert not proofs.exists() and "tree_ring_recall" not in tools.list_tools()
    (project / ".tree-ring/activation/a0lite-plugin.json").unlink()
    paths.set_trust(project, True)  # synthetic checkout and disposable home only
    await commands.run("tree-ring enable")
    await commands.run("tree-ring status")
    assert not proofs.exists()
    nested = project / "src"
    nested.mkdir()
    os.chdir(nested)

    async def save(fact):
        calls.append(("tree_ring_capture", {"event_type": "decision", "slot": 1, "summary": fact}))
        await agent.turn("synthetic prompt sentinel")
        result = agent.messages[-2]["content"]
        assert result.startswith("Saved: mem_"), result
        return result.split()[-1]

    chat.new()
    old = await save("Orchard uses blue widgets.")
    chat.new()
    new = await save("Orchard uses green widgets.")
    assert "blue widgets" in str(agent.messages[1])
    assert "blue widgets" not in str(agent.messages[0])
    tree("supersede", old, new)
    chat.new()
    calls.append(("tree_ring_recall", {"query": "Orchard"}))
    await agent.turn("look up the decision")
    for message in [agent.messages[1], agent.messages[-2]]:
        assert "green widgets" in str(message) and "blue widgets" not in str(message)
    await agent.turn("same chat")
    await commands.run("tree-ring recall Orchard")
    await commands.run("tree-ring status")
    receipts = list(proofs.rglob("*.json"))
    assert len(receipts) == 3
    assert all("widgets" not in p.read_text() and "sentinel" not in p.read_text() for p in receipts)
    assert "synthetic prompt sentinel" not in tree("export")
    binding = project / ".tree-ring/activation/a0lite-plugin.json"
    original = binding.read_bytes()
    binding.write_bytes(b"{}")
    chat.new()
    await agent.turn("malformed binding: chat should still work")
    assert "tree_ring_capture" not in tools.list_tools()
    assert "widgets" not in str(agent.messages)
    binding.write_bytes(original)
    other = nested / "other"
    (other / ".git").mkdir(parents=True)
    os.chdir(other)
    chat.new()
    await agent.turn("different checkout")
    assert "tree_ring_capture" not in tools.list_tools()
    assert "green widgets" not in str(agent.messages)
    assert not (other / ".tree-ring").exists()
    print(f"PASS: A0 Lite {VERSION}, {tree('--version').strip()}, scripted model, {len(receipts)} redacted receipts")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: probe-a0lite.py /path/to/app/a0lite plugin.zip")
    app, archive = [Path(arg).resolve() for arg in sys.argv[1:]]
    expected = archive.with_suffix(".zip.sha256").read_text().split()[0]
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        project = root / "Lite Workspace"
        (project / ".a0lite").mkdir(parents=True)
        folder = root / "host/config/.a0lite/plugins"
        folder.mkdir(parents=True)
        os.environ.clear()
        os.environ.update(HOME=str(root), PATH="/usr/bin:/bin", A0LITE_HOME=str(root / "host"))
        subprocess.run(["unzip", "-q", archive, "-d", folder], check=True)
        os.chdir(project)
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(app))
        asyncio.run(probe(project, folder / NAME / "bin/tree-ring"))
        os.chdir(project)
        host = [sys.executable, "-IB", app / "__main__.py"]
        subprocess.run([*host, "plugins", "off", NAME], check=True, capture_output=True)
        help_text = subprocess.check_output([*host, "help"], text=True)
        assert "tree-ring" not in help_text
        print("PASS: disabled plugin offers no command after restart")


if __name__ == "__main__":
    main()
