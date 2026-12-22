"""The test flows (examples/tests) pass in a real Wirefly: a real HomeKit bridge on this machine's network.

Each check is a small flow: an inject, the node under test, a Function comparing what happened with what is
expected (status "as expected" when it matches) and a Light on the Tests page; the Summary tab counts them.
The Bridge tab asks the bridge what the Home app asks before pairing: its HAP server (port 51836) and its
mDNS announcement. Open them yourself: install the pack in a project, copy examples/tests into it, open the
Tests page. Skipped with WIREFLY_NO_NETWORK=1 (no multicast on the machine, ports in use).
"""

from __future__ import annotations

import asyncio
import os
import shutil
import socket
from pathlib import Path

import pytest
import uvicorn
from wirefly.registry import default_registry
from wirefly.server import create_app
from wirefly.studio.worker import node_classes

import homekit_accessories
import homekit_bridge

PROJECT = Path(__file__).resolve().parent.parent / "examples" / "tests"
TIMEOUT = 60.0

pytestmark = [
    pytest.mark.lan,
    pytest.mark.skipif(os.environ.get("WIREFLY_NO_NETWORK") == "1", reason="WIREFLY_NO_NETWORK=1"),
]


async def test_every_check_of_the_test_flows_passes(tmp_path: Path) -> None:
    project = tmp_path / "tests"
    shutil.copytree(PROJECT, project)  # the app saves the project: keep the repository's copy as it is
    registry = default_registry()
    nodes = node_classes(homekit_bridge) + node_classes(homekit_accessories)
    registry.register_all([c for c in nodes if c.__dict__.get("type")], source="pack")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    sock.listen(64)

    app = create_app(project, registry=registry)
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning", lifespan="on"))
    serving = asyncio.create_task(server.serve(sockets=[sock]))
    try:
        while not server.started:
            assert not serving.done(), serving.exception()
            await asyncio.sleep(0.05)
        rt = app.state.runtime
        checks = sorted(n.id for n in rt.nodes.values() if n.type == "function" and n.id.endswith("-check"))
        assert len(checks) >= 40, checks

        def done(c: str) -> bool:
            return (rt.statuses.get(c) or {}).get("color") in ("green", "red")

        loop = asyncio.get_running_loop()
        deadline = loop.time() + TIMEOUT
        while loop.time() < deadline and not all(done(c) for c in checks):
            await asyncio.sleep(0.2)
        failed = {c: rt.statuses.get(c) for c in checks if (rt.statuses.get(c) or {}).get("text") != "as expected"}
        assert not failed, "checks not as expected:\n" + "\n".join(f"  {c}: {s}" for c, s in failed.items())
        await asyncio.sleep(0.3)  # the Summary tab counted every check through the link channel
        assert (rt.statuses.get("apple-home-summary-count") or {}).get("color") == "green", rt.statuses.get(
            "apple-home-summary-count"
        )
    finally:
        server.should_exit = True
        await serving
