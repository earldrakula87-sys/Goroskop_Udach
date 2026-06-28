import asyncio
import random
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

# 1. Инициализация бота (замените на свой токен)
import os
TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

# 2. Состояния для отслеживания шагов пользователя (FSM)
class HoroscopeStates(StatesGroup):
    choosing_sign = State()
    choosing_day = State()

# 3. Клавиатуры и данные
ZODIAC_SIGNS = [
    ["♈ Овен", "♉ Телец", "♊ Близнецы"],
    ["♋ Рак", "♌ Лев", "♍ Дева"],
    ["♎ Весы", "♏ Скорпион", "♐ Стрелец"],
    ["♑ Козерог", "♒ Водолей", "♓ Рыбы"]
]

DAYS_OF_WEEK = [
    ["Понедельник", "Вторник", "Среда"],
    ["Четверг", "Пятница", "Суббота"],
    ["Воскресенье"],
    ["🔙 Назад к знакам"]
]

# Обширная база исключительно позитивных и мотивирующих предсказаний
PREDICTIONS = [
    "Идеальное время для смелых шагов! Вселенная полностью на вашей стороне.",
    "Вас ждет неожиданный приятный сюрприз или встреча, которая круто поднимет настроение.",
    "Звезды говорят, что ваши труды скоро окупятся. Продолжайте уверенно двигаться вперед!",
    "Отличный момент, чтобы уделить время себе. Ваша внутренняя энергия сейчас обновляется.",
    "Сегодня вы станете настоящим источником вдохновения для окружающих. Улыбайтесь чаще!",
    "Финансовые потоки открыты для вас. Ожидайте хороших новостей, связанных с деньгами или работой.",
    "У вас внутри скрыт огромный потенциал. Настало время проявить свои лучшие качества!",
    "Маленькие радости создадут атмосферу большого счастья. Замечайте приятные мелочи.",
    "Любые преграды сегодня легко превратятся в новые возможности. Действуйте смело!",
    "Звезды сулят гармонию в отношениях. Близкие люди порадуют вас своим вниманием и теплом.",
    "Ваша интуиция сейчас на пике. Прислушайтесь к ней — она подскажет самый верный путь.",
    "Сегодня день легких решений. Проблемы, которые казались сложными, решатся сами собой.",
    "Вас ждет мощный прилив творческой энергии. Отличный день для генерации новых идей!",
    "Кто-то тайно восхищается вашей целеустремленностью. Скоро вы узнаете, кто это.",
    "Отпустите старые сомнения. Впереди вас ждет чистый лист и потрясающие перспективы.",
    "Ваше обаяние сегодня бьет все рекорды. Идеальный день для важных переговоров или свидания.",
    "Звезды советуют открыть сердце новому опыту. Вас ждет невероятно приятное открытие.",
    "День принесет ощущение свободы и легкости. Наслаждайтесь каждым моментом!",
    "Ваш оптимизм станет вашим главным супероружием. Вы способны заразить радостью любого.",
    "Ты идиот зачем сюда зашел? ИДИ НАХЕР ОТСЮДА!!!!",
    "Удачный день для планирования крупных целей. Все задуманное сейчас имеет двойную силу реализации."
]

def get_zodiac_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=sign) for sign in row] for row in ZODIAC_SIGNS],
        resize_keyboard=True,
        input_field_placeholder="Выберите ваш знак зодиака 👇"
    )

def get_days_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=day) for day in row] for row in DAYS_OF_WEEK],
        resize_keyboard=True,
        input_field_placeholder="Выберите день недели 👇"
    )

# 4. Обработка команды /start
@dp.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    welcome_text = (
        f"Привет, {message.from_user.first_name}! ✨\n\n"
        "Я твой проводник в мир позитивного будущего. "
        "Выбери свой знак зодиака, чтобы узнать, что приготовили для тебя звезды!"
    )
    await message.answer(text=welcome_text, reply_markup=get_zodiac_keyboard())
    await state.set_state(HoroscopeStates.choosing_sign)

# 5. Получение знака зодиака и переход к выбору дня
ALL_SIGNS = [sign for row in ZODIAC_SIGNS for sign in row]

@dp.message(HoroscopeStates.choosing_sign, F.text.in_(ALL_SIGNS))
async def sign_chosen(message: Message, state: FSMContext):
    await state.update_data(chosen_sign=message.text)
    await message.answer(
        text=f"Отлично! Знак **{message.text}** выбран.\nНа какой день недели ты хочешь получить предсказание?",
        reply_markup=get_days_keyboard(),
        parse_mode="Markdown"
    )
    await state.set_state(HoroscopeStates.choosing_day)

# 6. Обработка кнопки "Назад к знакам"
@dp.message(HoroscopeStates.choosing_day, F.text == "🔙 Назад к знакам")
async def go_back(message: Message, state: FSMContext):
    await message.answer("Хорошо, давай выберем другой знак:", reply_markup=get_zodiac_keyboard())
    await state.set_state(HoroscopeStates.choosing_sign)

# 7. Генерация финального позитивного предсказания
ALL_DAYS = [day for row in DAYS_OF_WEEK for day in row if day != "🔙 Назад к знакам"]

@dp.message(HoroscopeStates.choosing_day, F.text.in_(ALL_DAYS))
async def day_chosen(message: Message, state: FSMContext):
    user_data = await state.get_data()
    sign = user_data.get("chosen_sign")
    day = message.text
    
    # Чтобы предсказания не повторялись постоянно, выбираем случайное
    prediction = random.choice(PREDICTIONS)
    
    response = (
        f"🔮 **Позитивный гороскоп**\n\n"
        f"• **Знак:** {sign}\n"
        f"• **День:** {day}\n\n"
        f"✨ {prediction}\n\n"
        f"*Помни: твои мысли сегодня строят твое успешное завтра!* 🚀"
    )
    
    await message.answer(text=response, parse_mode="Markdown", reply_markup=get_zodiac_keyboard())
    # Возвращаем пользователя на шаг выбора знака, чтобы он мог сразу посмотреть другой прогноз
    await state.set_state(HoroscopeStates.choosing_sign)

# 8. Запуск бота
async def main():
    print("Бот запущен и готов дарить позитив на всю неделю!")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
