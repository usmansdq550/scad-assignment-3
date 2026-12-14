# Q4 - CampusEats order status using polling and SSE

import asyncio
import json
from contextlib import asynccontextmanager
from time import time

from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse

steps = ["received", "cooking", "ready"]
orders = {}
changed = asyncio.Condition()


async def update_orders():
    while True:
        await asyncio.sleep(5)
        async with changed:
            for number, order in orders.items():
                version = order["version"] + 1
                orders[number] = {"status": steps[version % 3], "version": version, "changed": time()}
            changed.notify_all()


@asynccontextmanager
async def lifespan(app: FastAPI):
    for number in range(1, 51):
        orders[number] = {"status": "received", "version": 0, "changed": time()}
    simulator = asyncio.create_task(update_orders())
    yield
    simulator.cancel()


app = FastAPI(lifespan=lifespan)


@app.get("/status")
async def status(order_id: int = Query(ge=1, le=50)):
    return orders[order_id]


async def updates(order_id: int):
    last_version = -1
    while True:
        async with changed:
            await changed.wait_for(lambda: orders[order_id]["version"] != last_version)
            order = orders[order_id]
        last_version = order["version"]
        yield f"data: {json.dumps(order)}\n\n"


@app.get("/stream")
async def stream(order_id: int = Query(ge=1, le=50)):
    return StreamingResponse(updates(order_id), media_type="text/event-stream")
