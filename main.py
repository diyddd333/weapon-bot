import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from g4f.client import Client

# --- НАСТРОЙКИ ---
TOKEN = ""
MY_CONTACT = "https://t.me/diyd3"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()
ai_client = Client()

# Клавиатура с кнопкой внизу
def get_main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🆘 Помощь")]],
        resize_keyboard=True
    )

# --- ОБРАБОТЧИКИ ---

# Твое новое приветствие
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        "Привет, я бот\n"
        "-который находит информацию. Пришли мне название или что ты хочешь, "
        "я найду для тебя его характеристики и фото.\n\n"
        "Бот был создан с @diyd3"
    )
    await message.answer(welcome_text, reply_markup=get_main_menu())

# Кнопка Помощь
@dp.message(F.text == "🆘 Помощь")
async def help_handler(message: types.Message):
    await message.answer(
        f"Нужна помощь? Есть вопросы по работе бота?\nПиши сюда: {MY_CONTACT}",
        reply_markup=get_main_menu()
    )

# Основная логика поиска
@dp.message()
async def search_handler(message: types.Message):
    if message.text == "🆘 Помощь":
        return

    query = message.text
    status_msg = await message.answer("🔍 Секунду, ищу полную информацию...")

    try:
        # Промт для нейросети, чтобы она выдавала четкие характеристики
        prompt = (
            f"Ты — эксперт-справочник. Найди информацию про: '{query}'. "
            f"Если это технический объект или оружие, напиши: страну, год, калибр/размеры, "
            f"вес, дальность и другие важные ТТХ. Если это человек — краткую биографию. "
            f"Пиши четко и по делу."
        )

        response = ai_client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )

        answer = response.choices[0].message.content

        # Отправляем ответ пользователю
        await status_msg.edit_text(
            f"📋 Результат по запросу: {query}\n\n{answer}\n\n_Создано с помощью @diyd3_",
            parse_mode="Markdown"
        )

    except Exception as e:
        logging.error(f"Ошибка: {e}")
        await status_msg.edit_text(
            "❌ Не удалось найти информацию. Попробуй уточнить запрос или обратись в поддержку.",
            reply_markup=get_main_menu()
        )

# --- ЗАПУСК ---
async def main():
    print("Бот успешно запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот выключен")