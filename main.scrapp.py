import os
import time
import re
import random
import asyncio
import aiohttp
import collections
import datetime
import threading
from telethon.sync import TelegramClient, events
from telethon.errors.rpcerrorlist import PhoneNumberBannedError
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup
from telethon.sessions import StringSession
import telebot

# ============================================================
# 🔧 VARIABLES DE ENTORNO (Railway)
# ============================================================
API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_ID = int(os.environ.get("CHANNEL_ID", 0))
PHONE_NUMBER = os.environ.get("PHONE_NUMBER", "+584123889230")
SESSION_STRING = os.environ.get("SESSION_STRING", "")

print("=" * 60)
print("🚀 INICIANDO CHERRY'S SCRAPPER EN RAILWAY")
print("=" * 60)
print(f"📱 API_ID: {API_ID}")
print(f"🔑 API_HASH: {'*' * 10 if API_HASH else '❌ FALTA'}")
print(f"🤖 BOT_TOKEN: {'*' * 10 if BOT_TOKEN else '❌ FALTA'}")
print(f"📢 CHANNEL_ID: {CHANNEL_ID}")
print(f"📞 PHONE_NUMBER: {PHONE_NUMBER}")
print(f"🔐 SESSION_STRING: {'✅ CONFIGURADA' if SESSION_STRING else '❌ FALTA'}")
print("=" * 60)

# Validar variables
if not API_ID or not API_HASH or not BOT_TOKEN or not CHANNEL_ID or not SESSION_STRING:
    print("❌ ERROR: Faltan variables de entorno.")
    print("\n⚠️ El bot se detendrá en 10 segundos...")
    time.sleep(10)
    exit(1)

# ============================================================
# CONFIGURACIÓN
# ============================================================
images_url = [
    'https://i.pinimg.com/736x/15/34/4b/15344bd52a7353aff866e496cbb6ab2f.jpg',
    'https://i.pinimg.com/1200x/75/80/d4/7580d454a944c95f5a4526ec0e662eb4.jpg',
    'https://i.pinimg.com/736x/86/6f/8c/866f8c98d3c1fc263b64333e90ee56ba.jpg',
    'https://i.pinimg.com/736x/b9/97/92/b99792a78c0d9d66ea862d3c7c60a0d2.jpg',
    'https://i.pinimg.com/1200x/98/e6/80/98e6805133f9769a3418766ac79c887c.jpg'
]

# Inicializar bot
bot = telebot.TeleBot(BOT_TOKEN)

# Caché para evitar duplicados
PROCESSED_CARD_NUMBERS = collections.deque(maxlen=1000)

# Cliente Telethon con SESSION_STRING
client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)
aiohttp_session = None

# Control de velocidad
publication_lock = asyncio.Lock()
last_publication_time = 0.0
PUBLICATION_DELAY_SECONDS = 5

# Variable para mantener el bot corriendo
KEEP_ALIVE = True

# ============================================================
# FUNCIÓN PARA MANTENER EL BOT VIVO
# ============================================================
def keep_alive():
    """Función que se ejecuta en un hilo para mantener el bot activo"""
    while KEEP_ALIVE:
        time.sleep(30)
        print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 💓 Heartbeat - Bot online")

# ============================================================
# FUNCIONES DE ENMASCARAMIENTO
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
# COMANDOS DE TELEBOT
# ============================================================
@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.reply_to(message, 
        "🤖 CHERRY'S SCRAPPER ACTIVADO!\n\n"
        "✅ Online 24/7 en Railway\n"
        "📌 Escucho mensajes con formato:\n"
        "`NUMERO|MES|AÑO|CVV`\n\n"
        "📌 Ejemplo:\n"
        "`4532015112830366|12|26|123`\n\n"
        "📌 Agregame a tus grupos y capturaré las CCs con STATUS Approved ✅"
    )

@bot.message_handler(commands=['status'])
def handle_status(message):
    """Muestra el estado del bot"""
    status_msg = (
        "📊 ESTADO DEL BOT\n"
        "=" * 30 + "\n"
        f"✅ Online: {datetime.datetime.now().strftime('%H:%M:%S')}\n"
        f"📦 Caché: {len(PROCESSED_CARD_NUMBERS)} tarjetas\n"
        f"⏱️ Delay: {PUBLICATION_DELAY_SECONDS}s\n"
        f"📢 Canal ID: {CHANNEL_ID}\n"
        "=" * 30
    )
    bot.reply_to(message, status_msg)

# ============================================================
# MANEJADOR DE EVENTOS DE TELETHON
# ============================================================
@client.on(events.NewMessage())
@client.on(events.MessageEdited())
async def handler(event):
    global last_publication_time, KEEP_ALIVE

    current_time_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    # Log de cada mensaje
    print(f"\n[{current_time_str}] 📩 Mensaje recibido")

    # Obtener información del chat
    try:
        chat = await event.get_chat()
        chat_title = chat.title if hasattr(chat, 'title') and chat.title else 'Chat Privado'
        print(f"📂 Chat: {chat_title} (ID: {event.chat_id})")
        print(f"📝 Mensaje: {event.message.message[:100]}...")
    except Exception as e:
        print(f"⚠️ Error: {e}")

    # Verificar formato de tarjeta
    message_get = event.message.message.upper()
    regex = r'(\d{14,16})\|(\d{1,2})\|(\d{2,4})\|(\d{3,4})'
    match = re.search(regex, message_get)

    if not match:
        return

    cc = match.group(1)
    print(f"✅ Tarjeta detectada: {cc}")

    # Verificar duplicados
    if cc in PROCESSED_CARD_NUMBERS:
        print(f"⏭️ Tarjeta ya procesada")
        return

    PROCESSED_CARD_NUMBERS.append(cc)
    print(f"💾 Añadida a caché")

    # Obtener datos de la tarjeta
    mes = match.group(2)
    years = match.group(3)
    cvv = match.group(4)
    card_info = match.group(0)

    # Obtener BIN
    print(f"🔍 Consultando BIN: {cc[:6]}")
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

    # Generar extras
    extra1, exp1_m, exp1_y = process_card_masking(card_info, match, 1)
    extra2, exp2_m, exp2_y = process_card_masking(card_info, match, 2)
    extra3, exp3_m, exp3_y = process_card_masking(card_info, match, 3)

    # ============================================================
    # 📅 SCAM DATE = FECHA REAL DE HOY
    # ============================================================
    now = datetime.datetime.now()
    scam_date = f"{now.day:02d} - {now.month:02d} - {now.year}"

    # ============================================================
    # 📝 CONSTRUIR MENSAJE CON FORMATO MONO PARA TODAS LAS CCS
    # ============================================================
    custom_message = f"""✸  𝗖𝗛𝗘𝗥𝗥𝗬'𝗦 𝗦𝗖𝗥𝗔𝗣𝗣𝗘𝗥.  —  [#{cc[:6]}]

 ✿   𝗖𝗖  →  <code>{card_info}</code>
 ✿    𝗦𝗧𝗔𝗧𝗨𝗦  →  Approved ✅
 ✿    𝗦𝗖𝗔𝗠 𝗗𝗔𝗧𝗘  →  {scam_date}

︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶
 ᨭ⠀ 𝗖𝗢𝗨𝗡𝗧𝗥𝗬  →  {country} {flag}
 ᨭ⠀ 𝗕𝗔𝗡𝗞  →  {bank}
 ᨭ⠀ 𝗜𝗡𝗙𝗢   →  {level} {types} {brand}

︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶︶
⠀۫ ︵‌ ⁺　⠀𝖣𝖠𝖳𝖠 𝖡𝖠𝖲𝖤 𝖤𝖷𝖳𝖱𝖠𝖲

<code>⇢  {extra1}|{exp1_m}|{exp1_y}|rnd</code>
<code>⇢  {extra2}|{exp2_m}|{exp2_y}|rnd</code>
<code>⇢  {extra3}|{exp3_m}|{exp3_y}|rnd</code>
"""

    # Botones
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("𖥻 INFO", url="https://t.me/infocherrys"),
        InlineKeyboardButton("𖥻 REFES", url="https://t.me/+oS0yU_A2yGxjMjQ0")
    )

    image_url = random.choice(images_url)

    print(f"📤 Publicando tarjeta {cc} con STATUS Approved ✅")

    # Publicar en el canal
    try:
        async with publication_lock:
            time_since_last = time.monotonic() - last_publication_time
            if time_since_last < PUBLICATION_DELAY_SECONDS:
                sleep_needed = PUBLICATION_DELAY_SECONDS - time_since_last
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
            print(f"✅ TARJETA {cc} PUBLICADA CON ÉXITO!")

    except Exception as e:
        print(f"❌ ERROR AL PUBLICAR: {e}")

# ============================================================
# MAIN - CON SESSION_STRING
# ============================================================
async def main():
    global aiohttp_session, last_publication_time, KEEP_ALIVE
    
    aiohttp_session = aiohttp.ClientSession()
    last_publication_time = time.monotonic()

    print("\n" + "=" * 60)
    print("🔄 INICIANDO CHERRY'S SCRAPPER CON SESSION_STRING...")
    print("=" * 60)

    # Iniciar el bot de Telebot en un hilo separado
    def run_bot():
        try:
            print("🤖 Bot de Telebot iniciado")
            bot.infinity_polling()
        except Exception as e:
            print(f"❌ Error en bot: {e}")

    thread = threading.Thread(target=run_bot, daemon=True)
    thread.start()

    # Iniciar hilo de keep alive
    alive_thread = threading.Thread(target=keep_alive, daemon=True)
    alive_thread.start()
    print("💓 Heartbeat iniciado")

    try:
        # Conectar con SESSION_STRING (NO pide código)
        await client.start()
        print("✅ Cliente Telethon conectado con SESSION_STRING!")
        
        # Verificar que la sesión es válida
        me = await client.get_me()
        print(f"👤 Conectado como: {me.first_name} (@{me.username})")
        
        print("👂 Escuchando mensajes en todos los chats...")
        print("📌 Buscando tarjetas con formato: CC|MM|YY|CVV")
        print("📌 Todas las tarjetas se publicarán con STATUS Approved ✅")
        print("📌 Todas las CCs en formato <code> para copiar fácilmente")
        print("=" * 60)
        
        # Enviar mensaje de inicio al canal
        try:
            await client.send_message(
                CHANNEL_ID, 
                "✅ CHERRY'S SCRAPPER ONLINE!\n"
                f"📅 Fecha: {datetime.datetime.now().strftime('%d - %m - %Y')}\n"
                "📌 Capturando tarjetas con STATUS Approved ✅\n"
                "📌 Todas las CCs en formato <code> para copiar"
            )
            print(f"✅ Mensaje de inicio enviado al canal {CHANNEL_ID}")
        except Exception as e:
            print(f"⚠️ No se pudo enviar mensaje al canal: {e}")
        
        # Mantener el bot corriendo INDEFINIDAMENTE
        while KEEP_ALIVE:
            try:
                await client.run_until_disconnected()
            except Exception as e:
                print(f"⚠️ Error en cliente: {e}")
                print("🔄 Intentando reconectar en 5 segundos...")
                await asyncio.sleep(5)
                try:
                    await client.start()
                    print("✅ Reconectado!")
                except Exception as reconnect_error:
                    print(f"❌ Error reconectando: {reconnect_error}")
                    await asyncio.sleep(10)

    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if aiohttp_session:
            await aiohttp_session.close()
            print("Sesión aiohttp cerrada.")

if __name__ == '__main__':
    print("🚀 CHERRY'S SCRAPPER INICIADO - MANTENIENDO ONLINE...")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("⏹️ Bot detenido manualmente")
    except Exception as e:
        print(f"❌ Error fatal: {e}")
        # Mantener el proceso vivo incluso con errores
        while True:
            print("🔄 Reiniciando bot en 10 segundos...")
            time.sleep(10)
            try:
                asyncio.run(main())
            except:
                continue
