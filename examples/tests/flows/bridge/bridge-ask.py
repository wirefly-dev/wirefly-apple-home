import asyncio

from pyhap.util import get_local_address

PORT = 51836


async def ask(send, msg):
    answer = None
    for _ in range(50):  # the server starts after the accessories: up to 10 s
        try:
            reader, writer = await asyncio.open_connection(get_local_address(), PORT)
            writer.write(b"GET /accessories HTTP/1.1\r\nHost: wirefly\r\n\r\n")
            await writer.drain()
            answer = (await asyncio.wait_for(reader.readline(), 5)).decode().strip()
            writer.close()
            break
        except OSError as exc:
            answer = f"{type(exc).__name__}: {exc}"
            await asyncio.sleep(0.2)
    msg["payload"] = answer
    await send(msg)


def on_message(msg, send):
    context.set("task", asyncio.ensure_future(ask(send, msg)))
