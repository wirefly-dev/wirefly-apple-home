import asyncio

from zeroconf import ServiceStateChange
from zeroconf.asyncio import AsyncServiceBrowser, AsyncServiceInfo, AsyncZeroconf

PORT = 51836
TYPE = "_hap._tcp.local."


async def look(send, msg):
    zc = AsyncZeroconf()
    names = set()

    def seen(zeroconf, service_type, name, state_change):
        if state_change is ServiceStateChange.Added:
            names.add(name)

    browser = AsyncServiceBrowser(zc.zeroconf, TYPE, handlers=[seen])
    found = None
    try:
        for _ in range(40):  # up to 20 s: the server starts after the accessories, then announces itself
            await asyncio.sleep(0.5)
            for name in list(names):
                info = AsyncServiceInfo(TYPE, name)
                if await info.async_request(zc.zeroconf, 1000) and info.port == PORT:
                    props = {k.decode(): (v or b"").decode() for k, v in info.properties.items()}
                    found = {"name": name, "port": info.port, **props}
                    break
            if found:
                break
    finally:
        await browser.async_cancel()
        await zc.async_close()
    msg["payload"] = found
    await send(msg)


def on_message(msg, send):
    context.set("task", asyncio.ensure_future(look(send, msg)))
