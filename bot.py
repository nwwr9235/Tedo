import os
import logging
from telegram import Update, ChatPermissions
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from datetime import datetime, timedelta

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

TOKEN = os.environ.get("BOT_TOKEN")

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    admins = await context.bot.get_chat_administrators(chat_id)
    return any(admin.user.id == user_id for admin in admins)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 مرحباً! أنا بوت إدارة المجموعات\n\n"
        "📋 الأوامر المتاحة:\n"
        "/ban - حظر مستخدم\n"
        "/unban - رفع الحظر\n"
        "/mute - كتم مستخدم\n"
        "/unmute - رفع الكتم\n"
        "/kick - طرد مستخدم\n"
        "/warn - تحذير مستخدم\n"
        "/rules - قواعد المجموعة\n"
        "/info - معلومات المجموعة\n"
        "/help - قائمة الأوامر"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛠 قائمة الأوامر:\n\n"
        "🔨 للأدمن فقط:\n"
        "/ban - حظر مستخدم (رد على رسالته)\n"
        "/unban - رفع الحظر\n"
        "/mute - كتم مستخدم ساعة\n"
        "/unmute - رفع الكتم\n"
        "/kick - طرد مستخدم\n"
        "/warn - تحذير (3 تحذيرات = حظر)\n\n"
        "📖 للجميع:\n"
        "/rules - قواعد المجموعة\n"
        "/info - معلومات المجموعة"
    )

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم المراد حظره")
        return
    user = update.message.reply_to_message.from_user
    await context.bot.ban_chat_member(update.effective_chat.id, user.id)
    await update.message.reply_text(f"🚫 تم حظر {user.first_name} بنجاح!")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return
    if not context.args:
        await update.message.reply_text("⚠️ اكتب: /unban @username")
        return
    try:
        user = await context.bot.get_chat(context.args[0])
        await context.bot.unban_chat_member(update.effective_chat.id, user.id)
        await update.message.reply_text(f"✅ تم رفع الحظر عن {user.first_name}!")
    except Exception:
        await update.message.reply_text("❌ حدث خطأ، تأكد من اسم المستخدم")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم المراد كتمه")
        return
    user = update.message.reply_to_message.from_user
    until = datetime.now() + timedelta(hours=1)
    permissions = ChatPermissions(can_send_messages=False)
    await context.bot.restrict_chat_member(
        update.effective_chat.id, user.id,
        permissions=permissions, until_date=until
    )
    await update.message.reply_text(f"🔇 تم كتم {user.first_name} لمدة ساعة!")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم")
        return
    user = update.message.reply_to_message.from_user
    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_polls=True,
        can_send_other_messages=True
    )
    await context.bot.restrict_chat_member(
        update.effective_chat.id, user.id, permissions=permissions
    )
    await update.message.reply_text(f"🔊 تم رفع الكتم عن {user.first_name}!")

async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم المراد طرده")
        return
    user = update.message.reply_to_message.from_user
    chat_id = update.effective_chat.id
    await context.bot.ban_chat_member(chat_id, user.id)
    await context.bot.unban_chat_member(chat_id, user.id)
    await update.message.reply_text(f"👢 تم طرد {user.first_name}!")

warnings = {}

async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم")
        return
    user = update.message.reply_to_message.from_user
    key = f"{update.effective_chat.id}_{user.id}"
    warnings[key] = warnings.get(key, 0) + 1
    count = warnings[key]
    if count >= 3:
        await context.bot.ban_chat_member(update.effective_chat.id, user.id)
        warnings[key] = 0
        await update.message.reply_text(f"🚫 {user.first_name} وصل 3 تحذيرات وتم حظره!")
    else:
        await update.message.reply_text(
            f"⚠️ تحذير لـ {user.first_name}\n"
            f"التحذيرات: {count}/3"
        )

async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📜 قواعد المجموعة:\n\n"
        "1️⃣ الاحترام المتبادل\n"
        "2️⃣ ممنوع السبّ والشتم\n"
        "3️⃣ ممنوع الإعلانات بدون إذن\n"
        "4️⃣ ممنوع السبام\n"
        "5️⃣ التزم بموضوع المجموعة\n\n"
        "⚠️ مخالفة القواعد = تحذير ثم حظر!"
    )

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    count = await context.bot.get_chat_member_count(chat.id)
    await update.message.reply_text(
        f"ℹ️ معلومات المجموعة:\n\n"
        f"📛 الاسم: {chat.title}\n"
        f"🆔 ID: {chat.id}\n"
        f"👥 الأعضاء: {count}"
    )

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        if not member.is_bot:
            await update.message.reply_text(
                f"👋 أهلاً {member.first_name}!\n"
                f"اكتب /rules لمعرفة قواعد المجموعة 📜"
            )

def main():
    if not TOKEN:
        print("❌ BOT_TOKEN غير موجود في المتغيرات!")
        return

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("warn", warn))
    app.add_handler(CommandHandler("rules", rules))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))

    print("✅ البوت يعمل الآن...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
