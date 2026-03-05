import logging
from telegram import Bot, Update, BotCommand
from telegram.error import BadRequest
import os
import random
from enum import Enum
import traceback
from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(BOT_TOKEN)


class CallbackData(Enum):
    HOME = "home"
    ME = "me"
    QUOTE = "quote"


# --- UI Components ---

def root_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("👤 Me", callback_data=CallbackData.ME.value),
            InlineKeyboardButton("🎲 Quote", callback_data=CallbackData.QUOTE.value)
        ],
        [InlineKeyboardButton("🏠 Home", callback_data=CallbackData.HOME.value)]
    ]
    return InlineKeyboardMarkup(keyboard)


# --- Action Handlers ---

async def send_response(update: Update, text: str, keyboard=None):
    """Unified helper to reply to a message or edit a callback button press."""
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text, reply_markup=keyboard, parse_mode="HTML")
    else:
        await update.message.reply_text(text=text, reply_markup=keyboard, parse_mode="HTML")


async def home(update: Update):
    await send_response(update, "<b>Welcome to the Root Menu</b>\nSelect an option below:", root_keyboard())


async def me(update: Update):
    user = update.effective_user
    text = f"<b>User Info:</b>\nID: <code>{user.id}</code>\nName: {user.first_name}"
    await send_response(update, text, root_keyboard())


async def quote(update: Update):
    lucky_number = random.randint(1, 100)
    text = f"<b>Your Daily Quote:</b>\n'Fortune favors the bold. Your lucky number is {lucky_number}.'"
    await send_response(update, text, root_keyboard())


async def text_echo(update: Update):
    await update.message.reply_text(f"Echo: {update.message.text}")


COMMAND_ROUTER = {
    "/start": home,
    "/home": home,
    "/me": me,
    "/quote": quote
}

CALLBACK_ROUTER = {
    CallbackData.HOME.value: home,
    CallbackData.ME.value: me,
    CallbackData.QUOTE.value: quote
}


async def configure_bot(webhook_url: str):
    logging.info(f"Configuring bot webhook at URL: {webhook_url}")
    commands = [
        BotCommand("home", "Main menu"),
        BotCommand("me", "Show my info"),
        BotCommand("quote", "Get a random number")
    ]
    await bot.set_my_commands(commands)
    await bot.set_webhook(webhook_url)


async def delete(update: Update):
    if update.message:
        chat_id = str(update.message.chat.id)
        message_id = str(update.message.message_id)
    elif update.callback_query:
        chat_id = str(update.callback_query.message.chat.id)
        message_id = str(update.callback_query.message.message_id)
    else:
        raise NotImplementedError()

    await bot.delete_message(chat_id=int(chat_id), message_id=int(message_id))


async def route_update(update: Update):
    user = update.effective_user
    if not user:
        return

    try:

        if update.callback_query:
            data = update.callback_query.data
            handler = CALLBACK_ROUTER.get(data)
            if handler:
                await handler(update)
            return

        if update.message and update.message.text:
            text = update.message.text.strip()

            if text.startswith("/"):
                command = text.split("@")[0].split(" ")[0]
                handler = COMMAND_ROUTER.get(command)
                if handler:
                    await handler(update)
                    await delete(update)
                else:
                    await delete(update)
                    await update.message.reply_text("Invalid command. Use the menu.")
            else:
                await text_echo(update)
    except BadRequest:
        logging.warning(f"Telegram bad request: {traceback.format_exc()}")
