import asyncio
from services import autodelete, scheduled, reminder, keepalive, dbindex


async def start_services(client):
    await dbindex.ensure_indexes()
    asyncio.create_task(autodelete.loop(client))
    asyncio.create_task(scheduled.loop(client))
    asyncio.create_task(reminder.loop(client))
    await keepalive.start()
