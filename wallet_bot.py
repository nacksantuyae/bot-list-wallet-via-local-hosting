import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import json
import os

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "TOKEN API TELEGRAM"
WALLET_FILE = "wallets.json"

def init_wallet_file():
    if not os.path.exists(WALLET_FILE):
        default_wallets = {
            "airdrop": [{"nama": f"Wallet Airdrop {i+1}", "address": f"0x...airdrop{i+1}"} for i in range(11)],
            "gacha": [{"nama": f"Wallet Gacha {i+1}", "address": f"0x...gacha{i+1}"} for i in range(11)],
            "mint": [{"nama": f"Wallet Mint {i+1}", "address": f"0x...mint{i+1}"} for i in range(11)]
        }
        with open(WALLET_FILE, 'w') as f:
            json.dump(default_wallets, f, indent=4)
        return default_wallets
    else:
        with open(WALLET_FILE, 'r') as f:
            return json.load(f)

def get_wallets():
    with open(WALLET_FILE, 'r') as f:
        return json.load(f)

def update_wallets(category, index, field, new_value):
    wallets = get_wallets()
    if category in wallets and 0 <= index < len(wallets[category]):
        wallets[category][index][field] = new_value
        with open(WALLET_FILE, 'w') as f:
            json.dump(wallets, f, indent=4)
        return True
    return False

def format_wallet_list(category, wallets):
    title = f"📋 **DAFTAR WALLET {category.upper()}**\n"
    title += "═" * 30 + "\n\n"
    
    wallet_list = ""
    for i, wallet in enumerate(wallets, 1):
        wallet_list += f"`{i}.` **{wallet['nama']}**\n   `{wallet['address']}`\n\n"
    
    return title + wallet_list

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📦 Airdrop Wallets", callback_data="show_airdrop")],
        [InlineKeyboardButton("🎮 Gacha Wallets", callback_data="show_gacha")],
        [InlineKeyboardButton("🖼️ Mint NFT Wallets", callback_data="show_mint")],
        [InlineKeyboardButton("📊 Semua Wallets", callback_data="show_all")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "👋 **Selamat datang di Wallet Manager Bot!**\n"
        "Pilih kategori wallet yang mau dilihat:\n",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def airdrop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    wallets = get_wallets()
    await update.message.reply_text(
        format_wallet_list("Airdrop", wallets["airdrop"]),
        parse_mode='Markdown'
    )

async def gacha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    wallets = get_wallets()
    await update.message.reply_text(
        format_wallet_list("Gacha", wallets["gacha"]),
        parse_mode='Markdown'
    )

async def mint(update: Update, context: ContextTypes.DEFAULT_TYPE):
    wallets = get_wallets()
    await update.message.reply_text(
        format_wallet_list("Mint NFT", wallets["mint"]),
        parse_mode='Markdown'
    )

async def all_wallets(update: Update, context: ContextTypes.DEFAULT_TYPE):
    wallets = get_wallets()
    
    message = "📋 **SEMUA WALLETS**\n"
    message += "═" * 30 + "\n\n"
    
    message += "**📦 AIRDROP (11 wallets):**\n"
    for i, w in enumerate(wallets["airdrop"], 1):
        message += f"`{i}.` **{w['nama']}**\n   `{w['address']}`\n\n"
    
    message += "**🎮 GACHA (11 wallets):**\n"
    for i, w in enumerate(wallets["gacha"], 1):
        message += f"`{i}.` **{w['nama']}**\n   `{w['address']}`\n\n"
    
    message += "**🖼️ MINT NFT (11 wallets):**\n"
    for i, w in enumerate(wallets["mint"], 1):
        message += f"`{i}.` **{w['nama']}**\n   `{w['address']}`\n\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def edit_wallet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        if len(args) < 4:
            await update.message.reply_text(
                "❌ **Cara pakai EDIT:**\n"
                "`/edit [kategori] [nomor] [nama/address] [value_baru]`\n\n"
                "**Contoh ganti NAMA:**\n"
                "`/edit airdrop 1 nama Wallet Andi`\n\n"
                "**Contoh ganti ADDRESS:**\n"
                "`/edit gacha 2 address 0x123abc...`",
                parse_mode='Markdown'
            )
            return
        
        category = args[0].lower()
        if category not in ["airdrop", "gacha", "mint"]:
            await update.message.reply_text("❌ Kategori harus airdrop/gacha/mint")
            return
        
        index = int(args[1]) - 1
        field = args[2].lower()
        
        if field not in ["nama", "address"]:
            await update.message.reply_text("❌ Field harus 'nama' atau 'address'")
            return
        
        new_value = " ".join(args[3:])
        
        if update_wallets(category, index, field, new_value):
            await update.message.reply_text(
                f"✅ **{field.capitalize()} wallet {category} nomor {args[1]} berhasil diupdate!**",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text("❌ Gagal update wallet. Cek kategori dan nomor!")
            
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    wallets = get_wallets()
    
    if query.data == "show_airdrop":
        await query.edit_message_text(
            format_wallet_list("Airdrop", wallets["airdrop"]),
            parse_mode='Markdown'
        )
    elif query.data == "show_gacha":
        await query.edit_message_text(
            format_wallet_list("Gacha", wallets["gacha"]),
            parse_mode='Markdown'
        )
    elif query.data == "show_mint":
        await query.edit_message_text(
            format_wallet_list("Mint NFT", wallets["mint"]),
            parse_mode='Markdown'
        )
    elif query.data == "show_all":
        message = "📋 **SEMUA WALLETS**\n"
        message += "═" * 30 + "\n\n"
        
        message += "**📦 AIRDROP:**\n"
        for i, w in enumerate(wallets["airdrop"], 1):
            message += f"`{i}.` **{w['nama']}**\n   `{w['address']}`\n\n"
        
        message += "**🎮 GACHA:**\n"
        for i, w in enumerate(wallets["gacha"], 1):
            message += f"`{i}.` **{w['nama']}**\n   `{w['address']}`\n\n"
        
        message += "**🖼️ MINT NFT:**\n"
        for i, w in enumerate(wallets["mint"], 1):
            message += f"`{i}.` **{w['nama']}**\n   `{w['address']}`\n\n"
        
        keyboard = [[InlineKeyboardButton("◀️ Kembali ke Menu", callback_data="back_to_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            message,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    elif query.data == "back_to_menu":
        keyboard = [
            [InlineKeyboardButton("📦 Airdrop Wallets", callback_data="show_airdrop")],
            [InlineKeyboardButton("🎮 Gacha Wallets", callback_data="show_gacha")],
            [InlineKeyboardButton("🖼️ Mint NFT Wallets", callback_data="show_mint")],
            [InlineKeyboardButton("📊 Semua Wallets", callback_data="show_all")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "👋 **Wallet Manager Bot**\n"
            "Pilih kategori wallet yang mau dilihat:\n",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
**🤖 BOT COMMANDS:**

/start - Tampilkan menu utama
/airdrop - Lihat 11 wallet airdrop (dengan nama)
/gacha - Lihat 11 wallet gacha (dengan nama)
/mint - Lihat 11 wallet mint NFT (dengan nama)
/all - Lihat semua wallet dengan nama

**🔧 ADMIN COMMANDS:**
/edit [kategori] [nomor] [nama/address] [value]

**Contoh ganti NAMA:**
`/edit airdrop 1 nama Wallet Zealy 1`
`/edit gacha 5 nama Wallet Gacha 5`

**Contoh ganti ADDRESS:**
`/edit mint 3 address 0x123abc...`

**📌 Kategori:** airdrop, gacha, mint
**Nomor:** 1-11
**Field:** nama atau address
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

def main():
    init_wallet_file()
    
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("airdrop", airdrop))
    app.add_handler(CommandHandler("gacha", gacha))
    app.add_handler(CommandHandler("mint", mint))
    app.add_handler(CommandHandler("all", all_wallets))
    app.add_handler(CommandHandler("edit", edit_wallet))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("🤖 Wallet Bot (Dengan Nama) is running... Tekan Ctrl+C buat stop")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
