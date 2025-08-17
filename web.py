import logging, os
from app import app as telegram
from fastapi import FastAPI, Request
import uvicorn

from telegram import Update, Bot

BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT = Bot(BOT_TOKEN)
# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    level=logging.DEBUG
)

app = FastAPI()


@app.get("/")
async def root():
    return {
        "message": "ok",
        "state": "running"
    }

@app.post("/telegram")
async def telegram_webhook(request: Request):
    update = Update.de_json(data= await request.json(), bot=BOT_TOKEN)
    await telegram.update_queue.put(update)
    return "OK"




