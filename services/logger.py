from config import LOG_CHANNEL


async def log(client, text):
    if not LOG_CHANNEL:
        return
    try:
        await client.send_message(LOG_CHANNEL, text)
    except Exception:
        pass
