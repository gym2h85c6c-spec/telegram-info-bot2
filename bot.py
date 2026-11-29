import os
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# Configure these values in your hosting provider's environment variables.
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/TON_CANAL")
CONTACT_USERNAME = os.getenv("CONTACT_USERNAME", "TON_PSEUDO")

# Edit these labels if the numbers refer to something specific in your game.
OFFERS = [
    ("Pack 100", "100", "300"),
    ("Pack 200", "200", "700"),
    ("Pack 500", "500", "2100"),
]

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💰 Voir les tarifs", callback_data="prices"),
            InlineKeyboardButton("❓ FAQ", callback_data="faq"),
        ],
        [
            InlineKeyboardButton("🛒 Commander", callback_data="order"),
        ],
        [
            InlineKeyboardButton("📢 Rejoindre le canal", url=CHANNEL_URL),
            InlineKeyboardButton("💬 Support", url=f"https://t.me/{CONTACT_USERNAME.lstrip('@')}"),
        ],
    ])


def prices_text() -> str:
    lines = ["💰 *Nos tarifs*\n"]
    for name, quantity, price in OFFERS:
        lines.append(f"• *{name}* — {quantity} : *{price}*")
    lines.append(
        "\nPour commander, appuie sur 🛒 *Commander* ou contacte le support. "
        "Les prix et la disponibilité sont à confirmer avant tout paiement."
    )
    return "\n".join(lines)


FAQ_TEXT = (
    "❓ *Questions fréquentes*\n\n"
    "• *Comment commander ?*\n"
    "Appuie sur « Commander », puis contacte le support pour confirmer les détails.\n\n"
    "• *Comment payer ?*\n"
    "Le support te communiquera les moyens de paiement disponibles après confirmation "
    "de la commande. Ne communique jamais ton mot de passe ni un code de vérification.\n\n"
    "• *Quand ma commande sera-t-elle traitée ?*\n"
    "Le délai dépend du jeu et de la disponibilité. Le support te le confirmera.\n\n"
    "• *Où suivre les annonces ?*\n"
    "Rejoins le canal avec le bouton « Rejoindre le canal »."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = (
        "👋 *Bienvenue chez LA SOURCE OFFICIELLE !*\n\n"
        "Retrouve nos offres, consulte la FAQ ou contacte notre support.\n"
        "Choisis une option ci-dessous 👇"
    )
    await update.effective_message.reply_text(
        message,
        reply_markup=main_menu(),
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)


async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == "prices":
        text = prices_text()
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 Commander", callback_data="order")],
            [InlineKeyboardButton("⬅️ Menu principal", callback_data="home")],
        ])
    elif query.data == "faq":
        text = FAQ_TEXT
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Menu principal", callback_data="home")],
        ])
    elif query.data == "order":
        text = (
            "🛒 *Passer une commande*\n\n"
            "Pour vérifier l'offre, le stock et les modalités, contacte notre support : "
            f"@{CONTACT_USERNAME.lstrip('@')}\n\n"
            "Indique le nom du jeu et l'offre souhaitée. "
            "Ne transmets jamais de mot de passe, code SMS ou code de connexion."
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "💬 Contacter le support",
                url=f"https://t.me/{CONTACT_USERNAME.lstrip('@')}",
            )],
            [InlineKeyboardButton("⬅️ Menu principal", callback_data="home")],
        ])
    else:
        text = (
            "👋 *Bienvenue chez LA SOURCE OFFICIELLE !*\n\n"
            "Retrouve nos offres, consulte la FAQ ou contacte notre support.\n"
            "Choisis une option ci-dessous 👇"
        )
        keyboard = main_menu()

    await query.edit_message_text(
        text,
        reply_markup=keyboard,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "La variable BOT_TOKEN est absente. Ajoute-la dans les variables "
            "d'environnement de ton hébergeur."
        )

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_handler))

    logger.info("Bot démarré.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
