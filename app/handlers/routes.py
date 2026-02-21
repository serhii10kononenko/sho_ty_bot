from pyexpat.errors import messages

from aiogram import Router, F #F - filter
from aiogram.filters import Command #імпортує клас Command
from aiogram.types import Message # дозволяє отримувати підказки працюючи із функцією .message (в функцію async def
#start треба вказати в параметр для message: тип данних Message (для підказок)
from aiogram.types import (InlineKeyboardMarkup, InlineKeyboardButton)
from aiogram.types import(
    callback_query, #для підказок для callback
    ReplyKeyboardMarkup,
    KeyboardButton, #класи для виведення клавіатур,
    InlineKeyboardMarkup, #описує де і які кнопки знаходяться
    InlineKeyboardButton #для опису конкретної однієї кнопки
)

from forms.user import Form
from aiogram.fsm.context import FSMContext # - для State (станів)
from aiogram import Bot #для роботи із обробкою документів, а також для розсилок користувачам
from aiogram.types import FSInputFile #для відправки файлу користувачу при виборі команди
import aiohttp  #для звернення за url адресою
import aiosqlite # - для роботи з БД
import asyncio #для створення пауз між розсилками

router = Router()

'''
def get_main_reply_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="/about")],
            [KeyboardButton(text="Старт"), KeyboardButton(text="Допомога")]
        ],
        resize_keyboard=True #щоб кнопочки виглядали охайно
    )
    return keyboard


def get_main_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Відвідати сайт", url="https://www.instagram.com/kononenko10serhii/")],
            [InlineKeyboardButton(text="Детальніше", callback_data="info_more")],
        ]
    )
    return keyboard

@router.callback_query(lambda c: c.data == "info_more") #дана функція виконується при натисканні саме на кнопку "детальніше
async def process_more_info(callback: CallbackQuery):
    await callback.message.answer("*Ось*, більш *детальна* інформація про нашого бота", parse_mode="Markdown")
    await callback.answer() #оскільки ми працюємо із callback (callback_data), то в кінці треба закрити callback.answer

#@router.message() #оброблює лише текст - будь-який
@router.message(Command("start"))
@router.message(F.text.lower() == "старт") #F - дозволяє додати будь-який текст, який буде спрацьовувати на команду start
#у нас функція спрацьовує на "старт" - додаємо lower, для більшого охоплення
async def start(message: Message):
    await message.answer("_Привіт!_ Я простий бот для *тебе* 🤝 \n\nНапиши /help для допомоги",
                         parse_mode="Markdown") #функція очікує чогось від користувача і після цього відповідає Hello
    #markdown - дозволяє форматувати текст як у телеграмі


@router.message(Command("help"))
async def help(message: Message):
    await message.answer(
        "Команди:\n<b>/start</b> - запустити бота\n <i>/help</i> - список <a href ='https://google.com'>команд</a>\n/about - про нас",
            parse_mode="HTML",
            reply_markup=get_main_reply_keyboard()) #в кнопку help додали клавіатуру reply..
    #форматування тексту через HTML - краще ніж Markdown


@router.message(Command("about"))
async def about(message: Message):
    await message.answer(f"Тут виводиться інформація про бота. Тебе звати: {message.from_user.first_name}",
            reply_markup=get_main_inline_keyboard())


@router.message()
async def mess(message: Message):
    await message.answer(f"{message.from_user.first_name}, твій текст - це приклад того, що зі мною ти можеш спілкуватись як захочеш")

'''
#FSM

'''
@router.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await message.answer("Почнемо заповнювати анкету!\nСпочатку введи своє імʼя: 👤")
    await state.set_state(Form.name) #вводимо те, що очікуємо отримати після попереднього речення (введе імʼя)
'''

@router.message(Command("cancel"))  #перенести вгору
async def cancel_form(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Анкету відхилено! 🗑")


# і далі можемо обробити отримання імʼя
@router.message(Form.name, F.text) #Form.name - працюємо із імʼям, F.text - отримую виключно текст
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text) #зберігаємо в нашу змінну текст, який введе користувач

    #тепер змінна №2 (вік)
    await message.answer("Чудово! ✔️\nА тепер введи, будь ласка, свій вік: 📝")
    await state.set_state(Form.age)


@router.message(Form.age, F.text)
async def process_age(message: Message, state: FSMContext):
    if not message.text.isdigit(): #перевірки
        await message.answer("Вік має бути числом 🔢")
        return #щоб вийти із цієї функції і наступний код не спрацьовує

    if int(message.text) < 1 or int(message.text) > 100:
        await message.answer("Вік має бути від 1 до 100 🔢")
        return

    await state.update_data(age=int(message.text))

    #тепер змінна №3 (e-mail)
    await message.answer("Ти класний кекс 🍰! Все зробив вірно 😏\nА тепер заповни, свій email: 📧")
    await state.set_state(Form.email)


@router.message(Form.email, F.text)
async def process_email(message: Message, state: FSMContext):
    email_text = message.text #створили зміну просто для зручності
    if "@" not in email_text or "." not in email_text: #перевірки
        await message.answer("Email - некоректний! 🗿")
        return #щоб вийти із цієї функції і наступний код не спрацьовує

    await state.update_data(email=email_text)

    data = await state.get_data() #функція, яка дозволяє отримати всі змінні які в state
    name = data["name"] #замінюємо для зручності
    age = data["age"]
    email = data["email"]


    await message.answer(f"Чудово! Анкета готова!✅\nІмʼя 👤: {name}\nВік 📝: {age}\nEmail 📧: {email}")
    await state.clear() #очищаються всі заповнені дані



#!!!!функція яка спрацьовує на відправку фото, відео, аудіо і т.д.!!!
@router.message(F.photo)
async def process_photo(message: Message):
    photo = message.photo[-1] #так як фото йде списком, то для нього береться індекс -1
    file_id = photo.file_id

    await message.answer(
        f"Ви відправили фото!\nID фото: <code>{file_id}</code>",
        parse_mode = "HTML"
    )

    await message.answer_photo(file_id, caption = "Ось ваше фото")


@router.message(F.video)
async def process_video(message: Message):
    video = message.video
    file_id = video.file_id
    duration = video.duration

    await message.answer(
        f"Ви відправили відео!\nID відео: <code>{file_id}</code>\nТривалість відео: <code>{duration}</code>",
        parse_mode = "HTML"
    )

    await message.answer_video(file_id, caption = "Ось ваше відео")


#робота з документами
@router.message(F.document)
async def process_document(message: Message, bot: Bot): #параметр Bot - щоб мати доступ до шляху файлу
    document = message.document
    file_id = document.file_id

    file = await bot.get_file(file_id)
    file_path = file.file_path

    local_path = f'assets/downloads/{document.file_name}'

    await bot.download_file(file_path = file_path, destination = local_path)

    await message.answer("Файл збережено!")


@router.message(Command("file")) #відправляє користувачу файл при виборі даної команди
async def send_file(message: Message):
    file = FSInputFile('assets/documents/file.txt')

    await message.answer_document(file)

#  Fake store ---- url

async def get_product(product_id):
    url = f"https://fakestoreapi.com/products/{product_id}" #вказуємо адресу, де будуть лише змінювати id товару
    #нижче виконується процес звернення за url адресою
    async with aiohttp.ClientSession() as session:
        async with session.get(url, ssl = False) as resp: #відповідь із сервера записується в змінну resp
            if resp.status == 404: #якщо статус не знайдено - нічого не повертаємо
                return None

            data = await resp.json() #отримуємо дані за url адресою (в форматі json зберігаються на сервері)
            return data

# @router.message(Command("start"))
# async def start(message: Message):
#     await message.answer(
#         "Привіт! Я простий бот-магазин.\nВведіть команду: /product ID\n\nПриклад: <b>/product 1</b>",
#         parse_mode = "HTML"
#     )

@router.message(Command("product"))
async def get_product_cmd(message: Message):
    parts = message.text.strip().split() #strip прибирає зайві пробіли на початку та в кінці split - розбиває по пробілу

    if len(parts) != 2: #якщо користувач увів значення не із двох частин /product 23 some
        await message.answer("Використай: /product 2")
        return

    product_id = parts[1] #друга частина яка має бути числом
    if not product_id.isdigit(): #якщо у нас друга частина не число
        await message.answer("ID товару має бути числом!")
        return

    await message.answer(f"Шукаю товар із ID: {product_id}")

    #опрацьовуємо помилки
    try:
        product = await get_product(int(product_id)) #наш id підставляється в функцію get_product
    except Exception:
        await message.answer("Не вдалось звернутись до серверу!")
        return

    if product is None: #якщо товар не знайдено - функція if resp.status == 404
        await message.answer("Такого товару не існує!")
        return

    title = product.get("title", "Відсутня назва") #намагаємось отримати title, якщо відсутній-свій текст
    price = product.get("price", "-")
    desc = product.get("description", "Без опису")
    category = product.get("category", "Відсутня категорія")
    image = product.get("image")

    text = (
        f"<b>{title}</b>\n\n"
        f"Категорія: <i>{category}</i>\n"
        f"Ціна: <b>{price}$</b>\n"
        f"Опис:\n{desc}"
    )

    #перевірка на зображення
    photo = FSInputFile('assets/images/No_image.png')
    await message.answer_photo(photo=photo, caption=text, parse_mode = "HTML")

    #!!!DATA_BASE!!!

DB_NAME = "Data.sql" #приймає будь-які назви та розширення

async def init_db(): #функція для побудови БД
    async with aiosqlite.connect(DB_NAME) as db: #створюється обʼєкт через який виконуватимуться команди
        await db.execute("""
                CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY,
                full_name TEXT,
                age INTEGER
                )
            """) #створюємо таблицю якщо не існує
        await db.commit() #дозволяє виконату команду


async def add_user(full_name, age): #додаємо поля які будуть заповнюватись
    async with aiosqlite.connect(DB_NAME) as db:
            await db.execute("INSERT INTO users (full_name, age) VALUES(?, ?)", (full_name, age)) #? ? - поки що нічого
        #не підставляємо, а пізніше в якості кортеджу через кому підставимо значення
            await db.commit()

async def get_users(): #ф-ція буде виводити всіх користувачів
    async with aiosqlite.connect(DB_NAME) as db:
            cursor = await db.execute("SELECT * FROM users")
            # await db.commit() не потрібний для виводу інформації
            result = await cursor.fetchall() # - fetchall - видає УСІ записи таблиці
    return result


# @router.message(Command("start"))
# async def start(message: Message):
#     await init_db()
#     await message.answer("Привіт!\nПропиши команду: /reg AGE!")


@router.message(Command("reg"))
async def reg(message: Message):
    parts = message.text.strip().split() #розбиваємо на частини текст користувача

    if len(parts) != 2 or not parts[1].isdigit(): #якщо не 2 частини або частина 2 не є числом
        await message.answer("Введи команду вірно!")
        return

    #якшо все вірно користувач увів, то заносимо дані в БД
    await add_user(message.from_user.full_name, int(parts[1])) #взяли за-змовчуванням повне імʼя і вік який увів користувач

    await message.answer("Готово!")


@router.message(Command("users")) #команда відображає усіх користувачів
async def users(message: Message):
    users = await get_users()

    if not users:
        await message.answer("В базі відсутні користувачі!")
        return

    text = "Користувачі в базі:\n\n"
    for _, full_name, age in users: #перебираємо лише 2 поля: імʼя та прізвище, ід не чіпаємо
        text += f"- {full_name} - <code>{age}</code>\n"

    await message.answer(text, parse_mode = "HTML")

#СТВОРЮЄМО РОЗСИЛКИ, ПІДПИСКИ ТА ВІДПИСКИ

subscribers = set() #створюємо множину, куди будуть вноситись дані користувачів (підписників)
async def notifier(bot: Bot): #функція для нескінченних розсилок
    while True:
        if subscribers:
            for user_id in subscribers: #перетворення на список
                try:
                    await bot.send_message(user_id, "Ну шо ти? Живий") #відправка повідомлення user_id через параметр bot
                except Exception:
                    pass
        await asyncio.sleep(10)

@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привіт!\n"
        "Я можу допомогти із розсилками\n\n"
        "Команди:\n"
        "/subscribe - підписатись на сповіщення\n"
        "/unsubscribe - відписка від сповіщень\n"
        "/subscribers - список підписників"
    )

@router.message(Command("subscribe"))   #підписка
async def subscribe(message: Message):
    user_id = message.from_user.id #дістаємо user_id користувача

    subscribers.add(user_id)

    await message.answer("Ви успішно підписались!")


@router.message(Command("unsubscribe"))     #відписка
async def unsubscribe(message: Message):
    user_id = message.from_user.id #дістаємо user_id користувача

    subscribers.discard(user_id)

    await message.answer("Ви успішно відписались від розсилок!")


@router.message(Command("subscribers"))     #відписка
async def subscribers_cmd(message: Message):
    if not subscribers:
        await message.answer("Поки що ніхто не зареєструвався")
        return
    text = "Підписники:\n"
    for uid in subscribers:
        text += f"{uid}\n"
    await message.answer(text)

    '''
    ВИВАНТАЖЕННЯ НА СЕРВЕР
    1) пишемо в терміналі pip freeze > requirements.txt - бере всі залежності до цього проєкту і розміщує їх
в файлі requirements.txt
    2) після цього потрібно завантажити файл requirements.txt в git репозиторій, для цього
вводимо в терміналі git init
    3) створюємо, якщо не створився, файл .gitignore та додаємо пишемо в ньому .env - щоб цей файл не 
завантажувався в репозиторій
    4) в терміналі git add . (файли додаються в локальне сховище)
    '''