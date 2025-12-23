import asyncio
import os
import yt_dlp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile
# db.py faylingizdan funksiyalarni chaqirib olamiz
from db import init_db, save_user, get_users_count

# --- KONFIGURATSIYA ---
# O'zingizning bot tokeningizni pastga qo'ying
BOT_TOKEN = "8573791952:AAGva0bUtFfGotNeZJFTNdFfjfNYc7U4qMg"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- START BUYRUG'I ---
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    save_user(message.from_user.id) # Yangi foydalanuvchini bazaga qo'shadi
    await message.answer(
        f"👋 Salom, {message.from_user.full_name}!\n"
        "📎 Menga Instagram Reels yoki YouTube link tashlang, men uni yuklab beraman.\n"
        "📊 Statistika uchun /stats buyrug'ini bosing."
    )

# --- STATISTIKA BUYRUG'I ---
@dp.message(Command("stats"))
async def stats_handler(message: types.Message):
    count = get_users_count() # Bazadagi jami odamlar sonini oladi
    await message.answer(f"📊 Botdan foydalanganlar jami soni: {count}")

# --- VIDEO YUKLASH LOGIKASI ---
@dp.message()
async def video_handler(message: types.Message):
    url = message.text
    
    # Faqat link bo'lsagina ishlaydi
    if not url.startswith(("http://", "https://")):
        return

    save_user(message.from_user.id) # Link tashlagan user ham bazaga kiradi
    status_msg = await message.answer("⏳ Video tayyorlanmoqda, biroz kuting...")

    # Fayl nomi har bir user uchun alohida bo'lishi kerak
    file_name = f"video_{message.from_user.id}.mp4"
    
    ydl_opts = {
        'outtmpl': file_name,
        'format': 'best[ext=mp4]/best', # Eng yaxshi mp4 format
        'max_filesize': 48 * 1024 * 1024, # 48MB (Telegram bepul botlar uchun limiti)
    }

    try:
        # Videoni yuklab olish
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # Videoni Telegramga yuborish
        video_file = FSInputFile(file_name)
        await message.answer_video(
            video=video_file, 
            caption="✅ Video tayyor! \n\nBotimizdan foydalanganingiz uchun rahmat!"
        )
        
        # Jarayon tugagach xabarni o'chirish va faylni tozalash
        await status_msg.delete()
        if os.path.exists(file_name):
            os.remove(file_name)

    except Exception as e:
        await status_msg.edit_text("❌ Xatolik! Link noto'g'ri yoki video hajmi juda katta (50MB+).")
        if os.path.exists(file_name):
            os.remove(file_name)

# --- BOTNI ISHGA TUSHIRISH ---
async def main():
    init_db() # users.db bazasini yaratish yoki tekshirish
    print("🚀 Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi.")