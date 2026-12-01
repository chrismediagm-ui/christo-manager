import os
import json

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = 8082007709

if not TOKEN:
    raise ValueError("Bot token not configured!")

# Server information
SERVERS = {
    1: ("Guchi_Embargo", "Christine_Arin"),
    2: ("Leo_Vercetti", "Trinity_Woods"),
    3: ("Guchi_Embargo", "Christine_Arin"),
    4: ("Alex_Uolter", "Tom_Hardly"),
    5: ("Leo_Vercetti", "Sandesh_Max"),
    6: ("Alex_Uolter", "Nini_Winborn"),
    7: ("Jacobs_Monarch", "No Info"),
    8: ("Leo_Vercetti", "Trevor_Vercetti"),
    9: ("Leo_Vercetti", "Sahil_Singh"),
    10: ("No Info", "No Info"),
    11: ("Jacobs_Monarch", "Anmol_Cena")
}


# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[
        InlineKeyboardButton(
            "❤️ I Agree",
            callback_data="agree"
        )
    ]]

    await update.message.reply_text(
        "❤️ Welcome to Chris Media CC!\n\n"
        "Would you like to interact with Christo Manager?\n\n"
        "Please agree to continue.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# HELP
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❤️ CHRISTO MANAGER — HELP\n\n"
        "/start - Start interacting with the bot\n"
        "/help - Find available commands\n"
        "/question - Ask your questions\n"
        "/suggestion - Share your suggestions\n"
        "/info - About Christine_Arin and Media Callascope\n"
        "/editor_info - Media Team Members\n"
        "/join - Information about joining the conversation\n"
        "/server_info - Choose your server\n"
        "/thank_christine - Support and appreciate Christine's work\n"
        "/broadcast - Create an announcement (admin only)"
    )


# INFO
async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❤️ Welcome to Chris Media CC!\n\n"
        "ABOUT CHRISTINE_ARIN\n\n"
        "Christine_Arin\n"
        "Deputy Chief Administrator of Server 01 and Server 03.\n\n"
        "Founder of Media Callascope of Grand Mobile EN Servers.\n\n"
        "📅 Foundation Date: 17.10.2026\n"
        "🏛️ Establishment Date: 19.11.2026\n\n"
        "🌐 COVERAGE\n"
        "Grand Mobile EN Servers\n"
        "Server 1 - Server 11\n\n"
        "Thank you for being part of our community! ❤️"
    )


# EDITORS INFO
async def editor_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        "❤️ CHRIS MEDIA CALLASCOPE\n"
        "MEDIA TEAM MEMBERS\n\n"
        "👑 MEDIA FOUNDER\n"
        "Christine_Arin\n\n"
        "🤝 CO-MEDIA MANAGER\n"
        "Myles_Warrens\n\n"
        "🎬 CO-MEDIA EDITING TEAM OF EN\n"
        "• Leona_Dsouza\n"
        "• Aniket_Singhania\n"
        "• Sonu_Shvarts\n"
        "• Rownuk_Patel\n"
        "• Monhark_Bharata\n"
        "• Herra_Kaif\n\n"
        "❤️ Thank you for being part of our media team!"
    )

    await update.message.reply_text(message)



# BROADCAST
CHANNEL_ID = "@chrismediaccGM"


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ You are not authorized to use this command.")
        return
    if update.effective_chat.type != "private":
        await update.message.reply_text(
            "Please open a private chat with @ChristoManager_Bot and use /broadcast there."
        )
        return

    context.user_data["broadcast_stage"] = "content"
    await update.message.reply_text(
        "📢 NEW BROADCAST\n\n"
        "Send the announcement as a text message or a photo with a caption.\n\n"
        "You can cancel anytime by sending /cancel."
    )


async def cancel_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("broadcast_stage", None)
    context.user_data.pop("broadcast_draft", None)
    await update.message.reply_text("❤️ Broadcast cancelled.")


async def handle_broadcast_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return False
    if context.user_data.get("broadcast_stage") != "content":
        return False

    message = update.message
    if message.photo:
        context.user_data["broadcast_draft"] = {
            "chat_id": message.chat_id,
            "message_id": message.message_id,
            "kind": "photo"
        }
    elif message.text:
        context.user_data["broadcast_draft"] = {
            "chat_id": message.chat_id,
            "message_id": message.message_id,
            "kind": "text"
        }
else:
        await message.reply_text("Please send text or a photo with an optional caption.")
        return True

    context.user_data["broadcast_stage"] = "destination"
    keyboard = [
        [
            InlineKeyboardButton("📣 Channel", callback_data="bc_dest:channel"),
            InlineKeyboardButton("👥 Groups", callback_data="bc_dest:groups")
        ],
        [InlineKeyboardButton("📣 + 👥 Both", callback_data="bc_dest:both")],
        [InlineKeyboardButton("❌ Cancel", callback_data="bc_cancel")]
    ]
    await message.reply_text(
        "Choose where this announcement should be sent:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return True


async def publish_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    draft = context.user_data.get("broadcast_draft")
    destination = context.user_data.get("broadcast_destination")
    if not draft or not destination:
        await query.edit_message_text("❌ Broadcast draft not found. Please start again with /broadcast.")
        return

    targets = []
    if destination in ("channel", "both"):
        targets.append(CHANNEL_ID)
    if destination in ("groups", "both"):
        targets.extend(load_groups().keys())

    if not targets:
        await query.edit_message_text(
            "❌ No groups are registered. Use /add_group inside each group first."
        )
        return

    sent = 0
    failed = []
    for target in targets:
        try:
            await context.bot.copy_message(
                chat_id=target,
                from_chat_id=draft["chat_id"],
                message_id=draft["message_id"]
            )
            sent += 1
        except Exception as error:
            failed.append(str(target))

    context.user_data.pop("broadcast_stage", None)
    context.user_data.pop("broadcast_draft", None)
    context.user_data.pop("broadcast_destination", None)

    result = f"❤️ Broadcast finished.\\n\\nSuccessfully sent: {sent}/{len(targets)}"
    if failed:
        result += "\\nFailed destinations: " + ", ".join(failed)
    await query.edit_message_text(result)


# QUESTIONS AND SUGGESTIONS
async def question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["submission_type"] = "Question"

    await update.message.reply_text(
        "❓ Please type your question below.\n\n"
        "Your message will be forwarded to Christine."
    )


async def suggestion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["submission_type"] = "Suggestion"

    await update.message.reply_text(
        "💡 Please type your suggestion below.\n\n"
        "Your message will be forwarded to Christine."
    )


async def receive_submission(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if await handle_broadcast_content(update, context):
        return

    submission_type = context.user_data.get("submission_type")

    if not submission_type:
        return

    user = update.effective_user
    message = update.message.text

    username = f"@{user.username}" if user.username else "No username"

    admin_message = (
        "❤️ NEW MESSAGE — CHRIS MEDIA CC\n\n"
        f"Type: {submission_type}\n"
        f"Name: {user.full_name}\n"
        f"Username: {username}\n"
        f"User ID: {user.id}\n\n"
        f"Message:\n{message}"
    )

    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_message
        )

        await update.message.reply_text(
            "❤️ Your message has been submitted successfully!\n\n"
            "Christine has received your message. Thank you!"
        )

    except Exception:
        await update.message.reply_text(
            "Sorry! Your message could not be delivered. Please try again later."
        )

    context.user_data.pop("submission_type", None)


# SERVER INFORMATION
async def server_info(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    keyboard = []

    for number in range(1, 12, 2):
        row = [
            InlineKeyboardButton(
                f"Server {number}",
                callback_data=f"server:{number}"
            )
        ]

        if number + 1 <= 11:
            row.append(
                InlineKeyboardButton(
                    f"Server {number + 1}",
                    callback_data=f"server:{number + 1}"
                )
            )

        keyboard.append(row)

    await update.message.reply_text(
        "🌐 SERVER INFORMATION\n\n"
        "Please select your server:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# BUTTON HANDLER
async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    if query.data == "bc_cancel":
        context.user_data.pop("broadcast_stage", None)
        context.user_data.pop("broadcast_draft", None)
        context.user_data.pop("broadcast_destination", None)
        await query.edit_message_text("❤️ Broadcast cancelled.")
        return

    if query.data.startswith("bc_dest:"):
        destination = query.data.split(":", 1)[1]
        context.user_data["broadcast_destination"] = destination
        draft = context.user_data.get("broadcast_draft")
        if not draft:
            await query.edit_message_text("❌ Draft not found. Please start again with /broadcast.")
            return
        keyboard = [[
            InlineKeyboardButton("✅ Publish now", callback_data="bc_send"),
            InlineKeyboardButton("❌ Cancel", callback_data="bc_cancel")
        ]]
        await query.edit_message_text(
            "👀 PREVIEW READY\n\n"
            f"Destination: {destination.title()}\n"
            "Your announcement is ready. Publish it now?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if query.data == "bc_send":
        await publish_broadcast(update, context)
        return

    if query.data == "agree":
        await query.edit_message_text(
            "❤️ Thank you for agreeing!\n\n"
            "Welcome to Chris Media CC.\n"
            "You can now interact with Christo Manager.\n\n"
            "Type /help to explore the commands."
        )
        return

    if query.data.startswith("server:"):
        number = int(query.data.split(":")[1])

        ca, dca = SERVERS[number]

        await query.edit_message_text(
            f"🌐 SERVER {number} INFORMATION\n\n"
            f"CA | {ca}\n"
            f"DCA | {dca}\n\n"
            f"❤️ You selected Server {number}."
        )


# JOIN
async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❤️ JOIN THE CONVERSATION\n\n"
        "You can interact with Christo Manager here.\n"
        "Use /question to ask something or /suggestion "
        "to share your ideas.\n\n"
        "To add the bot to a group, use its Telegram profile "
        "and select Add to Group."
    )


# ADMIN REPLY TO PLAYERS
async def reply_player(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ You are not authorized to use this command.")
        return

    if len(context.args) < 2:
        await update.message.reply_text(
            "❤️ Usage:\n"
            "/reply USER_ID Your message\n\n"
            "Example:\n"
            "/reply 123456789 Hello! Thank you for contacting us."
        )
        return

    try:
        player_id = int(context.args[0])
        answer = " ".join(context.args[1:])

        await context.bot.send_message(
            chat_id=player_id,
            text=f"❤️ Reply from Christine_Arin:\n\n{answer}"
        )

        await update.message.reply_text(
            "✅ Your reply has been sent successfully!"
        )

    except ValueError:
        await update.message.reply_text("❌ Invalid Telegram User ID.")

    except Exception as e:
        await update.message.reply_text(
            f"❌ Could not send the reply.\nReason: {e}"
        )


# BROADCAST GROUP MANAGEMENT

GROUPS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "broadcast_groups.json"
)

def load_groups():
    try:
        with open(GROUPS_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_groups(groups):
    with open(GROUPS_FILE, "w") as file:
        json.dump(groups, file, indent=4)


async def add_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Not authorized.")
        return

    chat = update.effective_chat

    if chat.type not in ("group", "supergroup"):
        await update.message.reply_text(
            "Please use /add_group inside the Telegram group you want to register."
        )
        return

    groups = load_groups()
    groups[str(chat.id)] = chat.title or "Unnamed Group"
    save_groups(groups)

    await update.message.reply_text(
        f"❤️ Group registered successfully!\n\n"
        f"Group: {chat.title}\n"
        f"Group ID: {chat.id}"
    )

async def my_groups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Not authorized.")
        return

    groups = load_groups()

    if not groups:
        await update.message.reply_text("No groups registered yet.")
        return

    message = "📢 REGISTERED BROADCAST GROUPS\n\n"

    for chat_id, name in groups.items():
        message += f"• {name}\nID: {chat_id}\n\n"

    await update.message.reply_text(message)


async def remove_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Not authorized.")
        return

    if not context.args:
        await update.message.reply_text(
            "Usage:\n/remove_group GROUP_ID"
        )
        return

   groups = load_groups()
    chat_id = context.args[0]

    if chat_id in groups:
        name = groups.pop(chat_id)
        save_groups(groups)

        await update.message.reply_text(
            f"❤️ Removed {name} from broadcast destinations."
        )
    else:
        await update.message.reply_text("Group not found.")


# THANK CHRISTINE
async def thank_christine(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    await update.message.reply_text(
        "❤️ Thank you for supporting Christine_Arin!\n\n"
        "Your appreciation means a lot. Thank you for being "
        "part of Chris Media CC!"
    )

    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                "❤️ Someone appreciated your work!\n\n"
                f"From: {user.full_name}\n"
                f"User ID: {user.id}"
            )
        )
    except Exception:
        pass


# BOT SETUP
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("question", question))
app.add_handler(CommandHandler("suggestion", suggestion))
app.add_handler(CommandHandler("info", info))
app.add_handler(CommandHandler("editor_info", editor_info))
app.add_handler(CommandHandler("join", join))
app.add_handler(CommandHandler("reply", reply_player))
app.add_handler(CommandHandler("add_group", add_group))
app.add_handler(CommandHandler("my_groups", my_groups))
app.add_handler(CommandHandler("remove_group", remove_group))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(CommandHandler("cancel", cancel_broadcast))
app.add_handler(CommandHandler("server_info", server_info))
app.add_handler(CommandHandler("thank_christine", thank_christine))

app.add_handler(CallbackQueryHandler(button_handler))
app.add_handler(
    MessageHandler(
        (filters.TEXT | filters.PHOTO) & ~filters.COMMAND,
        receive_submission
    )
)

print("❤️ Christo Manager is starting...")
app.run_polling()
