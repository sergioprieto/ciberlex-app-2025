"""
MS Teams Bot Framework compatible application
Use this for testing with Bot Framework Emulator
"""
from aiohttp import web
from botbuilder.core import BotFrameworkAdapterSettings, BotFrameworkAdapter
from botbuilder.schema import Activity
from bot_handler import CiberlexBot
import sys
import traceback
from dotenv import load_dotenv
import os

load_dotenv()

# Create adapter settings
# For local testing with emulator, you can leave these empty
settings = BotFrameworkAdapterSettings(
    app_id=os.getenv("MicrosoftAppId", ""),
    app_password=os.getenv("MicrosoftAppPassword", "")
)
adapter = BotFrameworkAdapter(settings)


# Error handler
async def on_error(context, error):
    """Handle errors"""
    print(f"\n[on_turn_error] unhandled error: {error}", file=sys.stderr)
    traceback.print_exc()
    await context.send_activity("Lo siento, el bot encontró un error.")


adapter.on_turn_error = on_error

# Create bot instance
bot = CiberlexBot()


# Message handler
async def messages(req: web.Request) -> web.Response:
    """Main bot message handler"""
    if "application/json" in req.headers.get("Content-Type", ""):
        body = await req.json()
    else:
        return web.Response(status=415)

    activity = Activity().deserialize(body)
    auth_header = req.headers.get("Authorization", "")

    try:
        response = await adapter.process_activity(activity, auth_header, bot.on_turn)
        if response:
            return web.json_response(data=response.body, status=response.status)
        return web.Response(status=201)
    except Exception as e:
        print(f"Error processing activity: {e}")
        traceback.print_exc()
        return web.Response(status=500)


# Configure web app
app = web.Application()
app.router.add_post("/api/messages", messages)

# Health check endpoint
async def health(req: web.Request) -> web.Response:
    return web.Response(text="Ciberlex Bot is running - Teams Emulator Mode")

app.router.add_get("/", health)

if __name__ == "__main__":
    try:
        print("=" * 60)
        print("🤖 Ciberlex Bot - MS Teams Emulator Mode")
        print("=" * 60)
        print(f"📍 Bot endpoint: http://localhost:3978/api/messages")
        print(f"🔧 Use Bot Framework Emulator to connect")
        print(f"📝 Leave App ID and Password empty for local testing")
        print("=" * 60)
        web.run_app(app, host="localhost", port=3978)
    except Exception as error:
        raise error
