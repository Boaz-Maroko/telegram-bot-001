import time
import asyncio

async def count():
    for i in range(10):
        await asyncio.sleep(2)
        if i == 9:
            return i

async def use_the_value():
    print("Waiting for result...")
    result = await count()
    print(f"This is the much awaited result: {result}")

asyncio.run(use_the_value())