import os
import time
import re
import random
import asyncio
import aiohttp
import collections
import datetime
from telethon.sync import TelegramClient, events
from telethon.errors.rpcerrorlist import PhoneNumberBannedError
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup
import telebot

# ============================================================
# 🔧 VARIABLES DE ENTORNO (Railway)
# ============================================================
API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_ID = int(os.environ.get("CHANNEL_ID", 0))
PHONE_NUMBER = os.environ.get("PHONE_NUMBER", "+584123889230")

# Validar que las variables necesarias estén configuradas
if not API_ID or not API_HASH or not BOT_TOKEN or not CHANNEL_ID:
    print("❌ ERROR: Faltan variables de entorno. Revisa:")
    print("  - API_ID")
    print("  - API_HASH")
    print("  - BOT_TOKEN")
    print("  - CHANNEL_ID")
    exit(1)

# ============================================================
# CONFIGURACIÓN
# ============================================================
images_url = [
    'https://i.pinimg.com/736x/4c/e0/6f/4ce06fcebb0a04d909aa1576ec95873f.jpg',
    'https://i.pinimg.com/736x/77/5c/cf/775ccf064684a7ea0f886b4a47fd23aa.jpg',
    'https://i.pinimg.com/736x/06/55/9b/06559b97ced10e030c88b4028890f7d9.jpg',
    'https://i.pinimg.com/736x/b9/03/8f/b9038fc97d38e0641750a6cad77dc1f8.jpg',
    'https://i.pinimg.com/736x/bb/95/bc/bb95bc1086d690e9be03b31e18d15a29.jpg'
]

bot = telebot.TeleBot(BOT_TOKEN)
PROCESSED_CARD_NUMBERS = collections.deque(maxlen=1000)
client = TelegramClient("extras", API_ID, API_HASH)
aiohttp_session = None

publication_lock = asyncio.Lock()
last_publication_time = 0.0
PUBLICATION_DELAY_SECONDS = 5

# ============================================================
# FUNCIONES
# ============================================================
def process_card_masking(card_info: str, match: re.Match, mask_type: int):
    processed_card = ""
    expiration_month = match.group(2)
    expiration_year = match.group(3)

    if mask_type == 1:
        processed_card = card_info[:12] + 'xxxx'
    elif mask_type == 2:
        processed_card = card_info[:10] + str(random.randint(10, 99)) + 'xxxx'
    elif mask_type == 3:
        processed_card = card_info[:10] + str(random.randint(10, 99)) + 'xxxx'
    elif mask_type == 4:
        processed_card = card_info[:8] + str(random.randint(0, 9)) + 'xxxxx' + str(random.randint(0, 9)) + 'x'
        expiration_month = str(random.randint(1, 12)).zfill(2)
        expiration_year = str(random.randint(2025, 2032))
    elif mask_type == 5:
        processed_card = card_info[:6] + 'x' + str(random.randint(10, 99)) + 'x' + str(random.randint(100, 999)) + 'xxx'
        expiration_month = str(random.randint(1, 12)).zfill(2)
        expiration_year = str(random.randint(2025, 2032))
    elif mask_type == 6:
        processed_card = card_info[:9] + str(random.randint(100, 999)) + 'xxxx'
        expiration_month = str(random.randint(1, 12)).zfill(2)
        expiration_year = str(random.randint(2025, 2032))
    elif mask_type == 7:
        processed_card = card_info[:9] + str(random.randint(100, 999)) + 'xxxx'
        expiration_month = str(random.randint(1, 12)).zfill(2)
        expiration_year = str(random.randint(2025, 2032))
    elif mask_type == 8:
        processed_card = card_info[:9] + str(random.randint(100, 999)) + 'xxxx'
        expiration_month = str(random.randint(1, 12)).zfill(2)
        expiration_year = str(random.randint(2025, 2032))
    
    return processed_card, expiration_month, expiration_year

# ============================================================
# MANEJADOR DE EVENTOS
# ============================================================
@client.on(events.NewMessage())
@client.on(events.MessageEdited())
async def handler(event):
    global last_publication_time

    current_time_str = datetime.datetime.now().strftime("%H:%M:%S")

    if event.is_private:
        chat_name = 'Chat privado'
    elif event.is_group:
        chat_name = f'Grupo: {event.chat.title}'
    else:
        chat_name = f'Canal: {event.chat.title}'

    message_get = event.message.message.upper()
    regex = r'(\d{14,16})\|(\d{1,2})\|(\d{2,4})\|(\d{3,4})'
    match = re.search(regex, message_get)

    if not match:
        return

    cc = match.group(1)

    if cc in PROCESSED_CARD_NUMBERS:
        print(f"[{current_time_str}] [{chat_name}] Tarjeta {cc} ya procesada. Ignorando.")
        return

    PROCESSED_CARD_NUMBERS.append(cc)
    print(f"[{current_time_str}] [{chat_name}] Nueva tarjeta: {cc}")

    mes = match.group(2)
    years = match.group(3)
    cvv = match.group(4)
    card_info = match.group(0)

    rs = {}
    try:
        async with aiohttp_session.get(f"https://bins.antipublic.cc/bins/{cc[:6]}") as resp:
            resp.raise_for_status()
            rs = await resp.json()
    except Exception:
        rs = {"brand": "N/A", "type": "N/A", "level": "N/A", "bank": "N/A", "country_name": "N/A", "country_flag": ""}

    brand = rs.get("brand", "N/A")
    types = rs.get("type", "N/A")
    level = rs.get("level", "N/A")
    bank = rs.get("bank", "N/A")
    country = rs.get("country_name", "N/A")
    flag = rs.get("country_flag", "")

    extra1, exp1_m, exp1_y = process_card_masking(card_info, match, 1)
    extra2, exp2_m, exp2_y = process_card_masking(card_info, match, 2)
    extra3, exp3_m, exp3_y = process_card_masking(card_info, match, 3)

    day_scam = str(random.randint(1, 28)).zfill(2)
    try:
        year_int = int(years)
        if year_int < 100:
            year_full = 2000 + year_int
        else:
            year_full = year_int
    except:
        year_full = 2026
    scam_date = f"{day_scam} - {mes} - {year_full}"

    custom_message = f"""✸  𝗖𝗛𝗘𝗥𝗥𝗬'𝗦 𝗦𝗖𝗥𝗔𝗣𝗣𝗘𝗥.  —  [#{cc[:6]}]

 ✿   𝗖𝗖  →  {card_info}
 ✿    𝗦𝗧𝗔𝗧𝗨𝗦  →  Approved.!! ✅
 ✿    𝗦𝗖𝗔𝗠 𝗗𝗔𝗧𝗘  →  {scam_date}

︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶
 ᨭ⠀ 𝗖𝗢𝗨𝗡𝗧𝗥𝗬  →  {country} {flag}
 ᨭ⠀ 𝗕𝗔𝗡𝗞  →  {bank}
 ᨭ⠀ 𝗜𝗡𝗙𝗢   →  {level} {types} {brand}

︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶
⠀۫ ︵‌ ⁺　⠀𝖣𝖠𝖳𝖠 𝖡𝖠𝖲𝖤 𝖤𝖷𝖳𝖱𝖠𝖲

⇢  {extra1}|{exp1_m}|{exp1_y}|rnd
⇢  {extra2}|{exp2_m}|{exp2_y}|rnd
⇢  {extra3}|{exp3_m}|{exp3_y}|rnd
"""

    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("𖥻 INFO", url="https://t.me/infocherrys"),
        InlineKeyboardButton("𖥻 REFES", url="https://t.me/+oS0yU_A2yGxjMjQ0")
    )

    image_url = random.choice(images_url)

    print(f'[{current_time_str}] {types} CARD: {card_info}')

    try:
        async with publication_lock:
            time_since_last = time.monotonic() - last_publication_time
            if time_since_last < PUBLICATION_DELAY_SECONDS:
                sleep_needed = PUBLICATION_DELAY_SECONDS - time_since_last
                print(f"[{current_time_str}] Esperando {sleep_needed:.2f}s antes de publicar {cc}...")
                await asyncio.sleep(sleep_needed)

            await asyncio.to_thread(
                bot.send_photo,
                CHANNEL_ID,
                image_url,
                caption=custom_message,
                reply_markup=keyboard,
                parse_mode='HTML'
            )

            last_publication_time = time.monotonic()
            print(f"[{current_time_str}] Tarjeta {cc} publicada exitosamente.")

    except Exception as e:
        print(f"[{current_time_str}] Error al enviar: {e}")

# ============================================================
# MAIN
# ============================================================
async def main():
    global aiohttp_session, last_publication_time
    aiohttp_session = aiohttp.ClientSession()
    last_publication_time = time.monotonic()

    try:
        await client.start(phone=PHONE_NUMBER)
        print("✅ Cliente Telethon iniciado, escuchando mensajes...")
        await client.run_until_disconnected()
    except PhoneNumberBannedError:
        print("❌ Número baneado. Revisa tu cuenta.")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
    finally:
        if aiohttp_session:
            await aiohttp_session.close()
            print("Sesión aiohttp cerrada.")

if __name__ == '__main__':
    asyncio.run(main())