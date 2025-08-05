import json
import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.enums import ContentType
from aiogram.filters import CommandStart, Command
import asyncio
import logging

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher()

MOVIE_FILE = "movies.json"

def load_movies():
    if os.path.exists(MOVIE_FILE):
        with open(MOVIE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_movies(data):
    with open(MOVIE_FILE, "w") as f:
        json.dump(data, f, indent=4)

@dp.message(CommandStart())
async def start_cmd(message: Message):
    await message.answer("🎬 Xush kelibsiz!\nKod yuboring va kino oling!")

@dp.message(F.from_user.id == ADMIN_ID, F.video)
async def save_video(message: Message):
    await message.reply("📥 Kino uchun kodni yozing:")
    dp["temp_video"] = message.video.file_id

@dp.message(F.from_user.id == ADMIN_ID, F.text)
async def save_movie_info(message: Message):
    if "temp_video" in dp:
        code = message.text.strip()
        file_id = dp.pop("temp_video")
        movies = load_movies()
        movies[code] = file_id
        save_movies(movies)
        await message.answer(f"✅ Kino saqlandi: kod — {code}")
    else:
        await message.answer("⚠ Hech qanday video yuborilmadi.")

@dp.message(Command("list"), F.from_user.id == ADMIN_ID)
async def list_movies(message: Message):
    movies = load_movies()
    if not movies:
        await message.answer("🎞 Hozircha hech qanday kino mavjud emas.")
        return
    text = "🎥 Saqlangan kinolar:\n"
    for code in movies:
        text += f"🔸 Kod: <code>{code}</code>\n"
    await message.answer(text)

@dp.message(Command("delete"), F.from_user.id == ADMIN_ID)
async def delete_movie(message: Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("❗ Iltimos, kodni kiriting: /delete <kod>")
        return
    code = parts[1].strip()
    movies = load_movies()
    if code in movies:
        del movies[code]
        save_movies(movies)
        await message.answer(f"🗑 Kino o‘chirildi: kod — {code}")
    else:
        await message.answer("❌ Bunday kod topilmadi.")

@dp.message(F.text)
async def get_movie(message: Message):
    code = message.text.strip()
    movies = load_movies()
    if code in movies:
        await message.answer_video(video=movies[code], caption=f"🎬 Kod: {code}")
    else:
        await message.answer("❌ Bunday kod mavjud emas.")

if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
