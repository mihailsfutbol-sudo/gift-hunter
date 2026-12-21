
import os
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎁 Все доступные подарки", callback_data="gifts")],
        [InlineKeyboardButton("💎 Редкость и характеристики", callback_data="info")],
        [InlineKeyboardButton("🔔 Мониторинг", callback_data="monitor")],
    ]

    await update.message.reply_text(
        "🎁 GIFT HUNTER\n\n"
        "Добро пожаловать!\n"
        "Здесь можно изучать Telegram Gifts.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def gifts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data != "gifts":
        await query.message.reply_text(
            "Эта функция будет добавлена в следующей версии."
        )
        return

    try:
        result = await context.bot.get_available_gifts()

        if not result.gifts:
            await query.message.reply_text("Подарки сейчас не найдены.")
            return

        lines = ["🎁 ДОСТУПНЫЕ TELEGRAM GIFTS\n"]

        for gift in result.gifts[:30]:
            lines.append(
                f"💎 ID: {gift.id}\n"
                f"⭐ Цена: {gift.star_count} Stars\n"
                f"📦 Осталось: {getattr(gift, 'remaining_count', 'Не указано')}\n"
            )

        await query.message.reply_text("\n".join(lines))

    except Exception:
        logging.exception("Gift loading error")
        await query.message.reply_text(
            "Не удалось загрузить подарки. Попробуй позже."
        )


def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        CallbackQueryHandler(gifts, pattern="^(gifts|info|monitor)$")
    )

    app.run_polling()


if __name__ == "__main__":
    main()
