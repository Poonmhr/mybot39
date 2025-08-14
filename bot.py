import telebot
from telebot import types
import os

BOT_TOKEN = '8414884117:AAGMtkz3OYfwWqIcXSwkTrcFqKBN0C3jCEE'
ADMIN_ID = 6407826141, 7322217925
ADMINS = [ADMIN_ID]
CHANNELS = ["@Maysan_Cyber1", "@legal_education15"]  # قناتك

bot = telebot.TeleBot(BOT_TOKEN)
USERS_FILE = "users.txt"
BANNED_FILE = "banned_users.txt"

# حفظ المستخدم
def save_user(user_id):
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w'): pass
    with open(USERS_FILE, 'r') as f:
        users = f.read().splitlines()
    if str(user_id) not in users:
        with open(USERS_FILE, 'a') as f:
            f.write(f"{user_id}\n")

# تحميل المحظورين
def load_banned():
    if not os.path.exists(BANNED_FILE):
        return set()
    with open(BANNED_FILE, "r") as f:
        return set(line.strip() for line in f.readlines())

# حفظ محظور جديد
def save_banned(user_id):
    banned = load_banned()
    if str(user_id) not in banned:
        with open(BANNED_FILE, "a") as f:
            f.write(str(user_id) + "\n")

# إزالة حظر (فك الحظر)
def remove_banned(user_id):
    banned = load_banned()
    if str(user_id) in banned:
        banned.remove(str(user_id))
        with open(BANNED_FILE, "w") as f:
            for u in banned:
                f.write(u + "\n")
        return True
    return False

# التحقق هل محظور
def is_banned(user_id):
    banned = load_banned()
    return str(user_id) in banned

# التحقق من الاشتراك
def check_subscription(user_id):
    for channel in CHANNELS:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status in ["left", "kicked"]:
                return False
        except:
            return False
    return True

# إرسال معلومات المستخدم الجديد للإدمن مع زر الحظر
def send_info_to_admins(user):
    try:
        photos = bot.get_user_profile_photos(user.id, limit=1)
        caption = f"👤 اسم: {user.first_name}\n🆔 آيدي: {user.id}\n📎 رابط: tg://user?id={user.id}"
        markup = types.InlineKeyboardMarkup()
        ban_btn = types.InlineKeyboardButton("🚫 حظر", callback_data=f"ban_{user.id}")
        markup.add(ban_btn)

        for admin_id in ADMINS:
            if photos.total_count > 0:
                file_id = photos.photos[0][0].file_id
                bot.send_photo(admin_id, file_id, caption=caption, reply_markup=markup)
            else:
                bot.send_message(admin_id, caption, reply_markup=markup)
    except Exception as e:
        print("خطأ عند إرسال معلومات المستخدم للإدمن:", e)

# أمر start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user = message.from_user
    user_id = user.id

    if is_banned(user_id):
        bot.send_message(message.chat.id, "❌ أنت محظور من استخدام البوت.")
        return

    # تحقق من الاشتراك
    if not check_subscription(user_id):
        markup = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            markup.add(types.InlineKeyboardButton(f"📢 اشترك في {ch}", url=f"https://t.me/{ch.replace('@','')}"))
        markup.add(types.InlineKeyboardButton("✅ تأكيد الاشتراك", callback_data="check_sub"))
        bot.send_message(message.chat.id, "⚠️ يجب الاشتراك في القناة أدناه قبل البدء:", reply_markup=markup)
        return

    save_user(user_id)

    # إرسال معلومات للمستخدم (بدون زر حظر)
    try:
        photos = bot.get_user_profile_photos(user_id, limit=1)
        caption = f"👤 اسم: {user.first_name}\n🆔 آيدي: {user_id}\n📎 رابط: tg://user?id={user_id}"
        if photos.total_count > 0:
            file_id = photos.photos[0][0].file_id
            bot.send_photo(message.chat.id, file_id, caption=caption)
        else:
            bot.send_message(message.chat.id, caption)
    except Exception as e:
        bot.send_message(message.chat.id, f"حدث خطأ: {e}")

    # إرسال نفس المعلومات للإدمن مع زر الحظر
    send_info_to_admins(user)

# زر تأكيد الاشتراك
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_sub_callback(call):
    user_id = call.from_user.id
    if is_banned(user_id):
        bot.answer_callback_query(call.id, "❌ أنت محظور من استخدام البوت.", show_alert=True)
        return
    if check_subscription(user_id):
        save_user(user_id)
        bot.edit_message_text("✅ تم التحقق! أرسل /start للمتابعة.", call.message.chat.id, call.message.message_id)
    else:
        bot.answer_callback_query(call.id, "❌ ما زلت غير مشترك في القناة", show_alert=True)

# تحويل رسائل المستخدمين إلى الأدمن
@bot.message_handler(func=lambda message: message.chat.id != ADMIN_ID and not message.text.startswith("/"))
def forward_to_admin(message):
    user = message.from_user
    if is_banned(user.id):
        bot.send_message(message.chat.id, "❌ أنت محظور من استخدام البوت.")
        return

    if not check_subscription(user.id):
        markup = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            markup.add(types.InlineKeyboardButton(f"📢 اشترك في {ch}", url=f"https://t.me/{ch.replace('@','')}"))
        markup.add(types.InlineKeyboardButton("✅ تأكيد الاشتراك", callback_data="check_sub"))
        bot.send_message(message.chat.id, "⚠️ يجب الاشتراك في القناة أولاً:", reply_markup=markup)
        return

    save_user(user.id)
    bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)
    bot.send_message(ADMIN_ID, f"📨 رسالة من @{user.username if user.username else 'مستخدم بدون يوزر'}\n🆔 ID: <code>{user.id}</code>", parse_mode="HTML")

# رد الأدمن على المستخدم
@bot.message_handler(func=lambda message: message.reply_to_message and message.chat.id == ADMIN_ID)
def reply_to_user(message):
    if message.reply_to_message.forward_from:
        user_id = message.reply_to_message.forward_from.id
        try:
            bot.send_message(user_id, f"{message.text}")
            bot.send_message(ADMIN_ID, "✅ تم إرسال الرد بنجاح")
        except:
            bot.send_message(ADMIN_ID, "❌ لم أتمكن من إرسال الرد.")

# زر حظر المستخدم
@bot.callback_query_handler(func=lambda call: call.data.startswith("ban_"))
def ban_user(call):
    if call.from_user.id in ADMINS:
        target_id = call.data.split("_")[1]
        save_banned(target_id)
        bot.answer_callback_query(call.id, f"✅ تم حظر المستخدم {target_id} من البوت.")
        try:
            bot.send_message(int(target_id), "❌ تم حظرك من استخدام البوت.")
        except:
            pass
    else:
        bot.answer_callback_query(call.id, "🚫 هذا الزر خاص بالإدمنية فقط")

# أمر حظر مستخدم
@bot.message_handler(commands=['ban'])
def ban_command(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "🚫 أنت غير مصرح لاستخدام هذا الأمر.")
        return
    
    args = message.text.split()
    if len(args) != 2 or not args[1].isdigit():
        bot.reply_to(message, "❌ يرجى كتابة الأمر بشكل صحيح:\n/ban user_id")
        return
    
    user_id = args[1]
    save_banned(user_id)
    bot.reply_to(message, f"✅ تم حظر المستخدم {user_id} من البوت.")
    
    try:
        bot.send_message(int(user_id), "❌ تم حظرك من استخدام البوت.")
    except:
        pass

# أمر فك الحظر
@bot.message_handler(commands=['unban'])
def unban_command(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "🚫 أنت غير مصرح لاستخدام هذا الأمر.")
        return
    
    if message.reply_to_message and message.reply_to_message.forward_from:
        user_id = message.reply_to_message.forward_from.id
    else:
        args = message.text.split()
        if len(args) == 2 and args[1].isdigit():
            user_id = int(args[1])
        else:
            bot.reply_to(message, "❌ يرجى الرد على رسالة المحظور أو كتابة /unban user_id")
            return

    if remove_banned(user_id):
        bot.reply_to(message, f"✅ تم فك الحظر عن المستخدم {user_id}.")
        try:
            bot.send_message(user_id, "✅ تم فك الحظر عنك ويمكنك الآن استخدام البوت.")
        except:
            pass
    else:
        bot.reply_to(message, "❌ هذا المستخدم غير محظور.")

# أمر الإذاعة
@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "🚫 أنت غير مصرح لاستخدام هذا الأمر.")
        return
    
    text = message.text.partition(' ')[2]
    if not text:
        bot.reply_to(message, "❌ اكتب رسالة الإذاعة بعد الأمر.")
        return
    
    try:
        with open(USERS_FILE, "r") as f:
            users = f.read().splitlines()
        sent = 0
        for user_id in users:
            if not is_banned(user_id):
                try:
                    bot.send_message(int(user_id), text)
                    sent += 1
                except:
                    pass
        bot.reply_to(message, f"✅ تم إرسال الإذاعة إلى {sent} مستخدم.")
    except Exception as e:
        bot.reply_to(message, f"❌ حدث خطأ: {e}")

# منع المحظورين من التفاعل
@bot.message_handler(func=lambda m: True)
def block_banned_users(message):
    if is_banned(message.from_user.id):
        try:
            bot.send_message(message.chat.id, "❌ أنت محظور من استخدام البوت.")
        except:
            pass
        return

print("🤖 البوت يعمل الآن...")
bot.polling(none_stop=True)