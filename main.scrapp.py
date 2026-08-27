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

print("=" * 60)
print("🚀 INICIANDO BOT CON DEBUG EXTREMO")
print("=" * 60)
print(f"📱 API_ID: {API_ID}")
print(f"🔑 API_HASH: {'*' * 10 if API_HASH else '❌ FALTA'}")
print(f"🤖 BOT_TOKEN: {'*' * 10 if BOT_TOKEN else '❌ FALTA'}")
print(f"📢 CHANNEL_ID: {CHANNEL_ID}")
print(f"📞 PHONE_NUMBER: {PHONE_NUMBER}")
print("=" * 60)

# Validar variables
if not API_ID or not API_HASH or not BOT_TOKEN or not CHANNEL_ID:
    print("❌ ERROR: Faltan variables de entorno.")
    exit(1)

# ============================================================
# PRUEBA 1: Enviar mensaje de inicio con telebot
# ============================================================
print("\n📤 PRUEBA 1: Enviando mensaje de inicio al canal...")
bot = telebot.TeleBot(BOT_TOKEN)

try:
    bot.send_message(CHANNEL_ID, "✅ BOT INICIADO CORRECTAMENTE!\nHora: " + datetime.datetime.now().strftime("%H:%M:%S"))
    print("✅ Mensaje de inicio ENVIADO con éxito al canal!")
except Exception as e:
    print(f"❌ ERROR al enviar mensaje de inicio: {e}")
    print("⚠️ POSIBLES CAUSAS:")
    print("  1. El bot NO es admin del canal")
    print("  2. CHANNEL_ID es incorrecto (debería empezar con -100...)")
    print("  3. El BOT_TOKEN es inválido")
    print("  4. El canal no existe o es privado")
    exit(1)

# ============================================================
# PRUEBA 2: Verificar que el bot puede enviar fotos
# ============================================================
print("\n📤 PRUEBA 2: Probando envío de foto...")
try:
    bot.send_photo(
        CHANNEL_ID,
        "https://i.pinimg.com/736x/4c/e0/6f/4ce06fcebb0a04d909aa1576ec95873f.jpg",
        caption="✅ Prueba de foto exitosa!"
    )
    print("✅ Foto enviada con éxito!")
except Exception as e:
    print(f"❌ ERROR al enviar foto: {e}")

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
# MANEJADOR DE EVENTOS CON DEBUG EXTREMO
# ============================================================
@client.on(events.NewMessage())
@client.on(events.MessageEdited())
async def handler(event):
    global last_publication_time

    current_time_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    # ⭐ LOG 1: Mensaje recibido
    print(f"\n{'='*60}")
    print(f"[{current_time_str}] 📩 EVENTO DETECTADO!")
    print(f"{'='*60}")

    # Información del mensaje
    print(f"📝 Mensaje raw: {event.message.message}")
    print(f"📝 Mensaje upper: {event.message.message.upper()}")
    
    if event.is_private:
        chat_name = 'Chat privado'
        print(f"👤 Tipo: Privado")
    elif event.is_group:
        chat_name = f'Grupo: {event.chat.title}'
        print(f"👥 Tipo: Grupo - {event.chat.title}")
    else:
        chat_name = f'Canal: {event.chat.title}'
        print(f"📢 Tipo: Canal - {event.chat.title}")
    
    print(f"🆔 Chat ID: {event.chat_id}")
    print(f"📄 Mensaje ID: {event.message.id}")

    # ⭐ LOG 2: Verificar formato
    message_get = event.message.message.upper()
    regex = r'(\d{14,16})\|(\d{1,2})\|(\d{2,4})\|(\d{3,4})'
    match = re.search(regex, message_get)

    if not match:
        print(f"❌ No coincide con el formato CC|MM|YY|CVV")
        print(f"📝 Se esperaba algo como: 4532015112830366|12|26|123")
        return

    print(f"✅ FORMATO CORRECTO!")

    # ⭐ LOG 3: Datos de la tarjeta
    cc = match.group(1)
    mes = match.group(2)
    years = match.group(3)
    cvv = match.group(4)
    card_info = match.group(0)
    
    print(f"💳 CC: {cc}")
    print(f"📅 Mes: {mes}")
    print(f"📅 Año: {years}")
    print(f"🔢 CVV: {cvv}")
    print(f"📋 Card info: {card_info}")

    # ⭐ LOG 4: Verificar duplicados
    if cc in PROCESSED_CARD_NUMBERS:
        print(f"⏭️ Tarjeta {cc} YA PROCESADA. Ignorando.")
        return

    PROCESSED_CARD_NUMBERS.append(cc)
    print(f"💾 Tarjeta {cc} añadida a caché. Caché tamaño: {len(PROCESSED_CARD_NUMBERS)}")

    # ⭐ LOG 5: Consultar BIN
    print(f"\n🔍 Consultando BIN: {cc[:6]}")
    rs = {}
    try:
        async with aiohttp_session.get(f"https://bins.antipublic.cc/bins/{cc[:6]}") as resp:
            resp.raise_for_status()
            rs = await resp.json()
        print(f"✅ BIN encontrado: {rs.get('bank', 'N/A')}")
    except Exception as e:
        print(f"❌ Error BIN: {e}")
        rs = {"brand": "N/A", "type": "N/A", "level": "N/A", "bank": "N/A", "country_name": "N/A", "country_flag": ""}

    brand = rs.get("brand", "N/A")
    types = rs.get("type", "N/A")
    level = rs.get("level", "N/A")
    bank = rs.get("bank", "N/A")
    country = rs.get("country_name", "N/A")
    flag = rs.get("country_flag", "")

    print(f"🏦 Banco: {bank}")
    print(f"🌍 País: {country} {flag}")
    print(f"💳 Info: {level} {types} {brand}")

    # ⭐ LOG 6: Generar extras
    print(f"\n🎨 Generando 3 extras...")
    extra1, exp1_m, exp1_y = process_card_masking(card_info, match, 1)
    extra2, exp2_m, exp2_y = process_card_masking(card_info, match, 2)
    extra3, exp3_m, exp3_y = process_card_masking(card_info, match, 3)
    print(f"✅ Extras generados")

    # ⭐ LOG 7: Generar fecha scam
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
    print(f"📅 Scam Date: {scam_date}")

    # ⭐ LOG 8: Construir mensaje
    print(f"\n📝 Construyendo mensaje...")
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
    print(f"✅ Mensaje construido, longitud: {len(custom_message)} caracteres")

    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("𖥻 INFO", url="https://t.me/infocherrys"),
        InlineKeyboardButton("𖥻 REFES", url="https://t.me/+oS0yU_A2yGxjMjQ0")
    )

    image_url = random.choice(images_url)
    print(f"🖼️ Imagen seleccionada: {image_url[:50]}...")

    # ⭐ LOG 9: Enviar
    print(f"\n📤 ENVIANDO al CHANNEL_ID: {CHANNEL_ID}")
    print(f"📝 Mensaje preview: {custom_message[:200]}...")

    try:
        async with publication_lock:
            time_since_last = time.monotonic() - last_publication_time
            if time_since_last < PUBLICATION_DELAY_SECONDS:
                sleep_needed = PUBLICATION_DELAY_SECONDS - time_since_last
                print(f"⏳ Esperando {sleep_needed:.2f}s (rate limit)...")
                await asyncio.sleep(sleep_needed)

            print(f"📤 Ejecutando bot.send_photo...")
            await asyncio.to_thread(
                bot.send_photo,
                CHANNEL_ID,
                image_url,
                caption=custom_message,
                reply_markup=keyboard,
                parse_mode='HTML'
            )

            last_publication_time = time.monotonic()
            print(f"✅✅✅ TARJETA {cc} PUBLICADA EXITOSAMENTE! ✅✅✅")

    except Exception as e:
        print(f"❌❌❌ ERROR al enviar: {e} ❌❌❌")
        import traceback
        traceback.print_exc()

# ============================================================
# MAIN
# ============================================================
async def main():
    global aiohttp_session, last_publication_time
    aiohttp_session = aiohttp.ClientSession()
    last_publication_time = time.monotonic()

    print("\n" + "=" * 60)
    print("🔄 INICIANDO CLIENTE TELETHON...")
    print("=" * 60)
    
    try:
        await client.start(phone=PHONE_NUMBER)
        print("✅ Cliente Telethon iniciado con éxito!")
        print("👂 Escuchando mensajes en TODOS los chats...")
        print("📌 Envía un mensaje con formato: CC|MM|YY|CVV")
        print("📌 Ejemplo: 4532015112830366|12|26|123")
        print("=" * 60)
        await client.run_until_disconnected()
    except PhoneNumberBannedError:
        print("❌ Número baneado. Revisa tu cuenta.")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if aiohttp_session:
            await aiohttp_session.close()
            print("Sesión aiohttp cerrada.")

if __name__ == '__main__':
    print("🚀 Ejecutando main...")
    asyncio.run(main())
