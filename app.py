limport logging
import os
import asyncio

from fastapi import FastAPI, Request, Response
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, CallbackQueryHandler, ConversationHandler
import uvicorn

# ==================== CONFIG ====================
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)

# ==================== TELEGRAM BOT ====================
app = ApplicationBuilder().token(BOT_TOKEN).build()

# stages
START_ROUTES, END_ROUTES = range(2)

# callback data
ONE, TWO, THREE, FOUR = range(4)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Get the user that sent the query
    user = update.message.from_user
    logging.debug(f"{user.username} started a conversation with the bot")
    keyboard = [
        [InlineKeyboardButton("1", callback_data=str(ONE)), InlineKeyboardButton("2", callback_data=str(TWO))],     
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Start handler, Choose a route", reply_markup=reply_markup)
    return START_ROUTES

async def start_over(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = Update.callback_query

    # answer the query
    await query.answer()

    keyboard = [
        [
            InlineKeyboardButton("1", callback_data=str(ONE)),
            InlineKeyboardButton("2", callback_data=str(TWO)),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text("Start handler, choose a route", reply_markup=reply_markup)
    return START_ROUTES

async def one(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [
            InlineKeyboardButton("3", callback_data=str(THREE)),
            InlineKeyboardButton("4", callback_data=str(FOUR)),
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "First Callback QueryHandler, Choose a route", reply_markup=reply_markup
    )
    return START_ROUTES

async def two(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [
            InlineKeyboardButton("1", callback_data=str(ONE)),
            InlineKeyboardButton("3", callback_data=str(THREE)),
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "Second Callback QueryHandler, Choose a route", reply_markup=reply_markup
    )
    return START_ROUTES

async def three(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [
            InlineKeyboardButton("Yes let's do it again", callback_data=str(ONE)),
            InlineKeyboardButton("No am good. Another time", callback_data=str(TWO)),
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "Third Callback QueryHandler, Do you want to start all over", reply_markup=reply_markup
    )
    return END_ROUTES


async def four(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [
            InlineKeyboardButton("2", callback_data=str(THREE)),
            InlineKeyboardButton("3", callback_data=str(FOUR)),
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "First Callback QueryHandler, Choose a route", reply_markup=reply_markup
    )
    return START_ROUTES

async def end(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "Alright see you next time"
    )
    return ConversationHandler.END


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(text=f"You selected {query.data}")

# -------------------- Handlers ------------------------------

conversation_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        START_ROUTES: [
            CallbackQueryHandler(one, pattern="^" + str(ONE) + "$"),
            CallbackQueryHandler(two, pattern="^" + str(TWO) + "$"),
            CallbackQueryHandler(three, pattern="^" + str(THREE) + "$"),
            CallbackQueryHandler(four, pattern="^" + str(FOUR) + "$"),
        ],
        END_ROUTES: [
            CallbackQueryHandler(start_over, pattern="^" + str(ONE) + "$"),
            CallbackQueryHandler(end, pattern="^" + str(THREE) + "$"),
        ],
    },
    fallbacks=[CommandHandler('start', start)]
)

# app.add_handler(CommandHandler("start", start))
# app.add_handler(CallbackQueryHandler(button))
app.add_handler(conversation_handler)

# ==================== FASTAPI WEB SERVER ====================
web_app = FastAPI()

@web_app.get("/")
async def root():
    return {
        "message": "ok",
        "state": "running"
        }
    


@web_app.post("/telegram")
async def telegram_webhook(request: Request):
    update = Update.de_json(data=await request.json(), bot=app.bot)
    await app.update_queue.put(update)
    return "OK"

# ==================== ENTRY POINT ====================
async def main():
    async with app:
        await app.initialize()
        await app.start()

        config = uvicorn.Config(web_app, host="localhost", port=8080, log_level="debug", reload=True)
        server = uvicorn.Server(config)
        await server.serve()

        await app.stop()
        await app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
