# Main entry - features are auto-loaded from plugins/, background jobs from services/
from pyrogram import Client, idle
from config import API_ID, API_HASH, BOT_TOKEN
from services.runner import start_services

app = Client("microdrama_bot", api_id=API_ID, api_hash=API_HASH,
             bot_token=BOT_TOKEN, plugins=dict(root="plugins"))


async def main():
    await app.start()
    await start_services(app)
    print("Bot started...")
    await idle()
    await app.stop()


if __name__ == "__main__":
    app.run(main())
