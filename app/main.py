#ще одна бібліотека по чат-ботам по типу Telebot, називається aiogram 3.x

#перш за все треба встановити в терміналі цю бібліотеку pip install aiogram
# в папці my_project створюємо новий файл (.env), який буде зберігати різні налаштування і зараз ми збережемо бот токен
#Чому це робиться? Якщо ми працюємо із ключами, то їх все ж краще розміщувати в окремих файлах для більщого захисту
#для роботи із зовнішнім файлом .env необхідно встановити ще одну бібліотеку pip install python-dotenv

from os import getenv #за допомогою getenv ми можемо діставати із файлу .env наш токен
import asyncio #- модуль який дозволяє створювати асинхронні функції
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from app.handlers.routes import notifier #виклика фу-ції із розсилками
from app.handlers.routes import router #із нашої створеної папки імпортуємо функцію router і відразу її підставляємо в
#dp.include_router(router) в цей параметр

load_dotenv() #викликаємо перед тим як будемо щось отримувати із файлу .env
TOKEN=getenv("BOT_TOKEN")


dp = Dispatcher() #на базі Dispatcher створили обʼєкт за допомогою якого будемо запускати нашого бота
dp.include_router(router) #на базі роутера створюємо різні обробник

#нижче декоратор router було перенесено в окремий файл routes.py
# @router.message() #оброблює лише текст - будь-який
# async def hello(message):
#     await message.answer("Hello") #функція очікує якесь повідомлення від користувача і після цього відповідає Hello
# pip install aiohttp - встановити, що дозволить посилатись по url адресі і отримувати взамін необхідну інфо


async def main(): #створили асинхронну функцію
    bot = Bot(token=TOKEN)

    asyncio.create_task(notifier(bot)) #запуск ф-ції перед запуском

    print("Start..")
    await dp.start_polling(bot)

if __name__ == '__main__': #запуск всього проєкту: якщо поточний файл запускається як основний файл, тоді звертаємось
    asyncio.run(main()) # до asyncio, звертаємось до run і будемо запускати функцію main

