import asyncio
import logging
import os
from typing import List

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ==================== CONFIGURACIÓN ====================
# 1. Token del bot de Telegram
TOKEN = os.getenv("TOKEN") or os.getenv("TELEGRAM_TOKEN", "")

# 2. Nombre exacto de la imagen guardada en la misma carpeta del script
#    Ejemplo: bienvenida.jpg
NOMBRE_IMAGEN = os.getenv("WELCOME_IMAGE", "bienvenida.jpg")

# 3. IDs de administradores autorizados (separados por comas)
DEFAULT_ADMIN_IDS = [8961473890]
# =======================================================

# Configuración del registro de errores en consola
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def get_admin_ids() -> List[int]:
    raw_value = os.getenv("ADMIN_ID", "")
    if raw_value:
        return [int(item.strip()) for item in raw_value.split(",") if item.strip()]
    return DEFAULT_ADMIN_IDS


def build_welcome_keyboard():
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("👤 Dueño", url="https://t.me/Angxlsz"),
                InlineKeyboardButton("🛒 Comprar", url="https://t.me/Angxlsz"),
            ]
        ]
    )


def build_welcome_caption(first_name: str, user_id: int | None = None) -> str:
    group_name = os.getenv("GROUP_NAME", "ANGXLS DATA")
    owner_username = os.getenv("OWNER_USERNAME", "Angxlz_bot")
    display_id = user_id if user_id is not None else "N/D"

    return (
        f"👋 ¡Hola, <b><u>{first_name}</u></b>! 🌟\n"
        f"Bienvenido/a a {group_name}\n\n"
        f"🆔 Usuario: {display_id}\n\n"
        f"👑 Contacto: @{owner_username}\n\n"
        f"⚠️ Este grupo es exclusivo para interactuar con el bot.\n"
        f"📋 Reglas:\n"
        f"1️⃣ Respetar al grupo y a sus miembros.\n"
        f"2️⃣ No chats entre integrantes.\n"
        f"3️⃣ No ventas.\n"
        f"4️⃣ No videos.\n"
        f"5️⃣ No enviar links.\n"
        f"6️⃣ No hacer spam.\n\n"
        f"🚨 Cualquier infracción causará un BAN INMEDIATO.\n\n"
        f"🤖 Comandos disponibles:\n"
        f"• /start — Registrarte.\n"
        f"• /me — ver tu perfil o membresía."
    )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id not in get_admin_ids():
        return

    await update.message.reply_text("✅ Acceso concedido. El administrador principal está activo.")


async def on_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id not in get_admin_ids():
        return

    await update.message.reply_text("🔴 El bot se está apagando...")
    raise SystemExit(0)


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id not in get_admin_ids():
        return

    await update.message.reply_text("👑 Administrador principal configurado correctamente.")


async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Procesa a cada usuario nuevo que entra al grupo
    if not update.message or not update.message.new_chat_members:
        return

    for member in update.message.new_chat_members:
        # Si el nuevo miembro es el propio bot, no envía mensaje
        if member.id == context.bot.id:
            continue

        first_name = member.first_name or "Usxr"

        caption = build_welcome_caption(first_name, member.id)

        reply_markup = build_welcome_keyboard()

        if os.path.exists(NOMBRE_IMAGEN):
            with open(NOMBRE_IMAGEN, "rb") as photo_file:
                await update.message.reply_photo(
                    photo=photo_file,
                    caption=caption,
                    parse_mode="HTML",
                    reply_markup=reply_markup,
                )
        else:
            logging.warning(f"No se encontró '{NOMBRE_IMAGEN}'. Enviando solo el texto.")
            await update.message.reply_text(
                text=caption,
                parse_mode="HTML",
                reply_markup=reply_markup,
            )


def main():
    if not TOKEN:
        logging.error("No se encontró el token del bot. Define TOKEN o TELEGRAM_TOKEN antes de iniciar.")
        return

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("on", on_command))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member)
    )

    print("🤖 El bot está encendido y escuchando nuevos miembros...")
    asyncio.set_event_loop(asyncio.new_event_loop())
    app.run_polling()


if __name__ == "__main__":
    main()
