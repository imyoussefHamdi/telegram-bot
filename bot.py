import telebot
from telebot import types
import threading
import time
import logging

# إعدادات التسجيل
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# -------------------- الإعدادات --------------------
TOKEN = "8731267897:AAGs0PLou9HfYeiM3Tjqm-vFpMiJeTP3DOg"
YOUR_USER_ID = 8261495187
# ---------------------------------------------------

bot = telebot.TeleBot(TOKEN)
user_data = {}
user_sessions = {}

print("=" * 50)
print("🤖 بوت التحكم المخصص قيد التشغيل...")
print(f"👑 معرف الأدمن: {YOUR_USER_ID}")
print("=" * 50)

# ---------------- دالة لإرسال الردود للأدمن ----------------
def send_to_admin(user_id, user_name, username, message_text, step_name):
    try:
        admin_msg = f"🔔 **رسالة جديدة من مستخدم**\n\n"
        admin_msg += f"👤 **الاسم:** {user_name}\n"
        if username:
            admin_msg += f"📱 **يوزر:** @{username}\n"
        admin_msg += f"🆔 **المعرف:** `{user_id}`\n"
        admin_msg += f"📍 **الخطوة:** {step_name}\n"
        admin_msg += f"💬 **الرسالة:** {message_text}\n"
        admin_msg += f"⏰ **الوقت:** {time.strftime('%Y-%m-%d %H:%M:%S')}"
        
        bot.send_message(YOUR_USER_ID, admin_msg, parse_mode='Markdown')
        logging.info(f"تم إرسال رد المستخدم {user_name} إلى الأدمن")
    except Exception as e:
        logging.error(f"خطأ في إرسال رسالة للأدمن: {e}")

# ---------------- دالة عداد الدقيقتين (120 ثانية) ----------------
def start_2min_timer(user_id, callback_function):
    """بدء عداد دقيقتين (120 ثانية)"""
    timer = threading.Timer(120.0, callback_function, args=[user_id])
    timer.start()
    return timer

def timer_expired(user_id):
    """لما الدقيقتين يخلصوا"""
    try:
        if user_id in user_sessions:
            user_sessions[user_id]['timer_active'] = False
            bot.send_message(user_id, "⏰ انتهى وقت الانتظار (دقيقتين). استخدم /start للبدء من جديد.")
    except Exception as e:
        logging.error(f"خطأ في انتهاء المؤقت: {e}")

# ---------------- أمر البدء ----------------
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    username = message.from_user.username
    
    user_data[user_id] = {
        'name': user_name,
        'username': username,
        'step': 'waiting_for_welcome'
    }
    
    user_sessions[user_id] = {
        'timer_active': False,
        'current_step': 'start'
    }
    
    # رسالة ترحيبية - إنت تكتبها
    welcome_text = "مرحباً بك في بوت الخدمات! 👋\n\n"
    welcome_text += "سيتم التواصل معك قريباً."
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("بدء الخدمة ✅"))
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)
    
    admin_msg = f"👤 **مستخدم جديد دخل البوت**\n\n"
    admin_msg += f"الاسم: {user_name}\n"
    if username:
        admin_msg += f"يوزر: @{username}\n"
    admin_msg += f"المعرف: `{user_id}`"
    
    bot.send_message(YOUR_USER_ID, admin_msg, parse_mode='Markdown')
    
    logging.info(f"مستخدم جديد: {user_name} (ID: {user_id})")

# ---------------- استقبال ضغط المستخدم على "بدء الخدمة" ----------------
@bot.message_handler(func=lambda message: message.text == "بدء الخدمة ✅")
def handle_start_service(message):
    user_id = message.from_user.id
    
    user_name = user_data.get(user_id, {}).get('name', 'غير معروف')
    username = user_data.get(user_id, {}).get('username')
    
    admin_question = f"📋 **المستخدم يريد بدء الخدمة**\n\n"
    admin_question += f"الاسم: {user_name}\n"
    if username:
        admin_question += f"يوزر: @{username}\n"
    admin_question += f"المعرف: `{user_id}`\n\n"
    admin_question += "ماذا تريد أن تفعل؟"
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("✏️ إرسال سؤال 1", callback_data=f"send_q1_{user_id}")
    btn2 = types.InlineKeyboardButton("✏️ إرسال سؤال 2", callback_data=f"send_q2_{user_id}")
    btn3 = types.InlineKeyboardButton("✅ إرسال الختام", callback_data=f"send_final_{user_id}")
    btn4 = types.InlineKeyboardButton("📝 رسالة مخصصة", callback_data=f"custom_msg_{user_id}")
    btn5 = types.InlineKeyboardButton("❌ رفض الطلب", callback_data=f"reject_{user_id}")
    markup.add(btn1, btn2, btn3, btn4, btn5)
    
    bot.send_message(YOUR_USER_ID, admin_question, reply_markup=markup)
    
    bot.send_message(user_id, "⏳ جاري تجهيز طلبك، الرجاء الانتظار...")
    
    # بدء عداد دقيقتين
    if user_id in user_sessions:
        user_sessions[user_id]['timer_active'] = True
        user_sessions[user_id]['timer'] = start_2min_timer(user_id, timer_expired)

# ---------------- معالجة ضغطات الأزرار من الأدمن ----------------
@bot.callback_query_handler(func=lambda call: True)
def handle_admin_buttons(call):
    if call.from_user.id != YOUR_USER_ID:
        bot.answer_callback_query(call.id, "❌ هذا الأمر للأدمن فقط")
        return
    
    data = call.data.split('_')
    action = data[0]
    
    if action == "send":
        question_type = data[1]
        target_user_id = int(data[2])
        
        bot.answer_callback_query(call.id, "✏️ اكتب السؤال الآن...")
        bot.send_message(YOUR_USER_ID, f"اكتب السؤال اللي عايز تبعته للمستخدم (السؤال {question_type}):")
        
        user_sessions['admin_waiting'] = {
            'type': 'question',
            'question_num': question_type,
            'target_user': target_user_id
        }
        
    elif action == "custom":
        target_user_id = int(data[2])
        
        bot.answer_callback_query(call.id, "✏️ اكتب الرسالة المخصصة...")
        bot.send_message(YOUR_USER_ID, "اكتب الرسالة اللي عايز تبعتها للمستخدم:")
        
        user_sessions['admin_waiting'] = {
            'type': 'custom',
            'target_user': target_user_id
        }
        
    elif action == "reject":
        target_user_id = int(data[1])
        
        bot.answer_callback_query(call.id, "❌ تم رفض الطلب")
        
        if target_user_id in user_sessions and user_sessions[target_user_id].get('timer'):
            user_sessions[target_user_id]['timer'].cancel()
        
        bot.send_message(target_user_id, "❌ عذراً، لم نتمكن من معالجة طلبك حالياً. حاول مرة أخرى لاحقاً.")
        bot.send_message(YOUR_USER_ID, f"✅ تم إعلام المستخدم {target_user_id} برفض الطلب")
        
    elif action == "final":
        target_user_id = int(data[1])
        
        bot.answer_callback_query(call.id, "✅ جاري إرسال رسالة الختام")
        
        if target_user_id in user_sessions and user_sessions[target_user_id].get('timer'):
            user_sessions[target_user_id]['timer'].cancel()
        
        # رسالة الختام مع العداد
        bot.send_message(target_user_id, "⏳ جاري معالجة الطلب... 0%")
        time.sleep(0.5)
        bot.send_message(target_user_id, "⏳ تم الغاء حظر رقمك من المرسلات العامه... 25%")
        time.sleep(0.5)
        bot.send_message(target_user_id, "⏳ تم الغاء حظر رقمك من الجروبات... 50%")
        time.sleep(0.5)
        bot.send_message(target_user_id, "⏳ تم الغاء حظرك من القنوات... 75%")
        time.sleep(0.5)
        bot.send_message(target_user_id, "✅ تم عمل كل العمليات الازمة بنجاح... 100%")
        time.sleep(1)
        bot.send_message(target_user_id, "✨ شكراً لاستخدامك خدمتنا")
        
        bot.send_message(YOUR_USER_ID, f"✅ تم إرسال رسالة الختام للمستخدم {target_user_id}")

# ---------------- استقبال الرسائل من الأدمن ----------------
@bot.message_handler(func=lambda message: message.from_user.id == YOUR_USER_ID and 'admin_waiting' in user_sessions)
def handle_admin_message(message):
    admin_input = user_sessions['admin_waiting']
    target_user_id = admin_input['target_user']
    
    if admin_input['type'] == 'question':
        question_num = admin_input['question_num']
        question_text = message.text
        
        bot.send_message(target_user_id, question_text)
        
        # بدء عداد دقيقتين للمستخدم
        if target_user_id in user_sessions:
            user_sessions[target_user_id]['timer'] = start_2min_timer(target_user_id, timer_expired)
            user_sessions[target_user_id]['current_step'] = f'waiting_answer_{question_num}'
        
        bot.reply_to(message, f"✅ تم إرسال السؤال للمستخدم {target_user_id}")
        
    elif admin_input['type'] == 'custom':
        custom_text = message.text
        bot.send_message(target_user_id, custom_text)
        bot.reply_to(message, f"✅ تم إرسال الرسالة المخصصة للمستخدم {target_user_id}")
    
    del user_sessions['admin_waiting']

# ---------------- استقبال ردود المستخدمين ----------------
@bot.message_handler(func=lambda message: message.from_user.id in user_sessions and user_sessions[message.from_user.id].get('current_step', '').startswith('waiting_answer'))
def handle_user_reply(message):
    user_id = message.from_user.id
    user_name = user_data.get(user_id, {}).get('name', 'غير معروف')
    username = user_data.get(user_id, {}).get('username')
    
    if user_id in user_sessions and user_sessions[user_id].get('timer'):
        user_sessions[user_id]['timer'].cancel()
    
    step_name = user_sessions[user_id]['current_step']
    send_to_admin(user_id, user_name, username, message.text, step_name)
    
    bot.reply_to(message, "✅ تم استلام ردك، شكراً لك")
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("✏️ سؤال تاني", callback_data=f"send_q1_{user_id}")
    btn2 = types.InlineKeyboardButton("✅ ختام", callback_data=f"final_{user_id}")
    btn3 = types.InlineKeyboardButton("📝 رسالة مخصصة", callback_data=f"custom_msg_{user_id}")
    markup.add(btn1, btn2, btn3)
    
    bot.send_message(YOUR_USER_ID, f"📬 المستخدم رد على السؤال. ماذا تريد الآن؟", reply_markup=markup)

# ---------------- معالجة أي رسائل أخرى ----------------
@bot.message_handler(func=lambda message: True)
def handle_other(message):
    user_id = message.from_user.id
    
    if user_id in user_data:
        if user_id in user_sessions and user_sessions[user_id].get('timer_active'):
            bot.reply_to(message, "⏳ يرجى الانتظار حتى انتهاء الوقت المطلوب (دقيقتين)...")
        else:
            bot.reply_to(message, "استخدم /start للبدء من جديد.")
    else:
        bot.reply_to(message, "مرحباً! استخدم /start للبدء.")

# ---------------- تشغيل البوت ----------------
if __name__ == "__main__":
    print("\n🔄 جاري تشغيل البوت...")
    print("✅ البوت جاهز لاستقبال الرسائل!\n")
    
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"❌ حدث خطأ: {e}")
            time.sleep(5)
            print("🔄 محاولة إعادة التشغيل...")