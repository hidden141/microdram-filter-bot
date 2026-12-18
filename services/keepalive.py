# Tiny web server so Render "web service" stays alive (only if PORT is set)
from aiohttp import web
from config import PORT


async def start():
    if not PORT:
        return
    app = web.Application()
    app.router.add_get("/", lambda r: web.Response(text="ROAROIC bot running"))
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()
