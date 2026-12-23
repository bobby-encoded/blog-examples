import asyncio

db_calls = 0


async def load(key):
    global db_calls
    db_calls += 1
    await asyncio.sleep(0.1)
    return f"<html for {key}>"


naive: dict[str, str] = {}


async def get_naive(key):
    if key not in naive:
        naive[key] = await load(key)
    return naive[key]


coalesced: dict[str, str] = {}
in_flight: dict[str, asyncio.Task] = {}


async def get_single_flight(key):
    if key in coalesced:
        return coalesced[key]
    task = in_flight.get(key)
    if task is None:
        task = in_flight[key] = asyncio.create_task(load(key))
    try:
        coalesced[key] = await task
        return coalesced[key]
    finally:
        in_flight.pop(key, None)


async def main():
    global db_calls
    await asyncio.gather(*(get_naive("home-page") for _ in range(100)))
    print(f"naive:         100 requests -> {db_calls} DB calls")
    db_calls = 0
    await asyncio.gather(*(get_single_flight("home-page") for _ in range(100)))
    print(f"single-flight: 100 requests -> {db_calls} DB call")


asyncio.run(main())
