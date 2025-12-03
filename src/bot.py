import logging
from pathlib import Path
from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)
from personas import PersonaManager
from style_model import generate_post_sync
import config

# Логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

CHOOSING_PERSONA, TYPING_TOPIC = range(2)

base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / "data"

try:
    persona_manager = PersonaManager(data_dir)
    logger.info(f"Loaded {len(persona_manager.personas)} personas")
except Exception as e:
    logger.error(f"Error loading personas: {e}")
    persona_manager = None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not persona_manager or len(persona_manager.personas) == 0:
        await update.message.reply_text("База персон недоступна. Проверьте папку data и файлы JSON.")
        return ConversationHandler.END

    keyboard = [[p.name] for p in persona_manager.personas]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    await update.message.reply_text(
        "Привет! Выбери автора, в стиле которого хочешь получить пост:",
        reply_markup=reply_markup
    )
    return CHOOSING_PERSONA

async def choose_persona(update: Update, context: ContextTypes.DEFAULT_TYPE):
    selected_name = update.message.text
    persona = persona_manager.get_persona_by_name(selected_name)
    if not persona:
        await update.message.reply_text("Не удалось найти автора, попробуйте еще раз.")
        return CHOOSING_PERSONA

    context.user_data["persona"] = persona
    await update.message.reply_text(
        f"Вы выбрали: {persona.name}. Теперь напишите тему для поста.",
        reply_markup=ReplyKeyboardRemove()
    )
    return TYPING_TOPIC

async def receive_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    topic = update.message.text
    persona = context.user_data.get("persona")
    if not persona:
        await update.message.reply_text("Ошибка: автор не выбран. Начните заново с /start.")
        return ConversationHandler.END

    await update.message.reply_text("Генерирую пост… Подождите немного.")

    #генерация через google ai studio
    post = generate_post_sync(persona.id, topic)

    await update.message.reply_text(post)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Операция отменена.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def main():
    app = ApplicationBuilder().token(config.TELEGRAM_BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING_PERSONA: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_persona)],
            TYPING_TOPIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_topic)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    logger.info("Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    main()
