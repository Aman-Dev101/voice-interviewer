import asyncio, json, websockets

async def main():
    url = "ws://127.0.0.1:8000/interview"
    async with websockets.connect(url, ping_timeout=None) as ws:
        async for raw in ws:
            m = json.loads(raw)
            if m["type"] == "token":
                print(m["text"], end="", flush=True)
            elif m["type"] in ("end", "retry"):
                await ws.send(await asyncio.to_thread(input, "\nAnswer: "))
            elif m["type"] == "done":
                for t in m["results"]:
                    print(t.get("score"), t.get("feedback"))
            elif m["type"] == "error":
                print(m["text"])

asyncio.run(main())