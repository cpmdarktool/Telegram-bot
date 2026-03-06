import telebot
from telebot import types
import random
import time

TOKEN = '8620022584:AAFteibFwXdzxVHJcQL4blsCLXuv-1FOWfA'

bot = telebot.TeleBot(TOKEN)

# Админ
ADMIN_USERNAME = '@nokyl'
ADMIN_ID = 5769248725

# Словарь для хранения баланса пользователей
user_balance = {}

# Функция проверки админа
def is_admin(user_id, username):
    if user_id == ADMIN_ID:
        return True
    if username and username.lower() == ADMIN_USERNAME.lower().replace('@', ''):
        return True
    return False

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    
    # Выдаем стартовый баланс новым пользователям
    if user_id not in user_balance:
        user_balance[user_id] = 1000
    
    text = f"🎰 Добро пожаловать в Однорукого бандита!\n\n"
    text += f"💰 Твой баланс: {user_balance[user_id]} монет\n\n"
    text += "🎮 **Как играть:**\n"
    text += "1️⃣ Отправь в чат **ОДИН** эмодзи 🎰\n"
    text += "2️⃣ Бот прокрутит барабан\n"
    text += "3️⃣ Если выпадет **777** - ты выиграл!\n\n"
    text += "💸 Одна прокрутка стоит **50 монет**\n"
    text += "🏆 Выигрыш за 777: **+500 монет**\n\n"
    text += "💰 /balance - проверить баланс\n"
    
    # Если пользователь - админ, показываем админ-команды
    if is_admin(user_id, message.from_user.username):
        text += "\n👑 **Админ-команды:**\n"
        text += "/add @username сумма - пополнить баланс\n"
        text += "Пример: /add @nokyl 1000\n"
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton('💰 Баланс')
    btn2 = types.KeyboardButton('🎰 Кинуть 🎰')
    markup.add(btn1, btn2)
    
    bot.send_message(message.chat.id, text, reply_markup=markup)

@bot.message_handler(commands=['balance'])
def check_balance(message):
    user_id = message.from_user.id
    args = message.text.split()
    
    if len(args) > 1 and is_admin(user_id, message.from_user.username):
        username = args[1].replace('@', '').lower()
        found = False
        
        for uid, balance in user_balance.items():
            try:
                chat = bot.get_chat(uid)
                if chat.username and chat.username.lower() == username:
                    bot.send_message(message.chat.id, f"💰 Баланс @{username}: {balance} монет")
                    found = True
                    break
            except:
                continue
        
        if not found:
            bot.send_message(message.chat.id, f"❌ Пользователь @{username} не найден")
    else:
        balance = user_balance.get(user_id, 0)
        bot.send_message(message.chat.id, f"💰 Твой баланс: {balance} монет")

@bot.message_handler(commands=['add'])
def add_money(message):
    user_id = message.from_user.id
    
    if not is_admin(user_id, message.from_user.username):
        bot.send_message(message.chat.id, "❌ Эта команда только для админа!")
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, "❌ Используй: /add @username сумма")
        return
    
    username = args[1].replace('@', '').lower()
    
    try:
        amount = int(args[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной!")
            return
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма должна быть числом!")
        return
    
    # Ищем пользователя
    found_user_id = None
    found_username = None
    
    if username == ADMIN_USERNAME.lower().replace('@', ''):
        found_user_id = ADMIN_ID
        found_username = ADMIN_USERNAME
    else:
        for uid, balance in user_balance.items():
            try:
                chat = bot.get_chat(uid)
                if chat.username and chat.username.lower() == username:
                    found_user_id = uid
                    found_username = chat.username
                    break
            except:
                continue
    
    if found_user_id:
        user_balance[found_user_id] = user_balance.get(found_user_id, 0) + amount
        bot.send_message(message.chat.id, f"✅ Баланс @{found_username} пополнен на {amount} монет!\n💰 Новый баланс: {user_balance[found_user_id]}")
        
        try:
            bot.send_message(found_user_id, f"💰 Админ пополнил баланс на {amount} монет!\nТекущий баланс: {user_balance[found_user_id]}")
        except:
            pass
    else:
        bot.send_message(message.chat.id, f"❌ Пользователь @{username} не найден")

@bot.message_handler(func=lambda message: True)
def handle_game(message):
    user_id = message.from_user.id
    
    # Проверяем наличие баланса
    if user_id not in user_balance:
        user_balance[user_id] = 1000
    
    # Обработка кнопок
    if message.text == '💰 Баланс':
        bot.send_message(message.chat.id, f"💰 Твой баланс: {user_balance[user_id]} монет")
        return
    
    if message.text == '🎰 Кинуть 🎰':
        bot.send_message(message.chat.id, "🎰 Отправь один эмодзи 🎰 в чат!")
        return
    
    # Проверяем, что отправлен именно эмодзи 🎰
    if message.text != '🎰':
        bot.reply_to(message, "❌ Нужно отправить только один эмодзи 🎰\nПример: просто напиши 🎰")
        return
    
    # Проверяем баланс
    if user_balance[user_id] < 50:
        bot.send_message(message.chat.id, f"❌ Недостаточно монет! Нужно 50, у тебя {user_balance[user_id]}")
        return
    
    # Списываем стоимость игры
    user_balance[user_id] -= 50
    
    # Эффект прокрутки
    spin_msg = bot.send_message(message.chat.id, "🎰 Кручу барабан... 🎰")
    time.sleep(1.5)
    
    # Генерируем случайное число от 1 до 100
    # 777 выпадает с вероятностью 10% (можно изменить)
    random_number = random.randint(1, 100)
    
    # Проверяем выигрыш
    if random_number <= 10:  # 10% шанс выигрыша
        win_amount = 500
        user_balance[user_id] += win_amount
        
        result_text = f"🎰🎰🎰 **777 ВЫИГРЫШ!** 🎰🎰🎰\n\n"
        result_text += f"🍀 Тебе выпало счастливое число!\n"
        result_text += f"💰 Выигрыш: +{win_amount} монет\n"
        result_text += f"💰 Новый баланс: {user_balance[user_id]}"
        
        bot.edit_message_text(result_text, chat_id=message.chat.id, message_id=spin_msg.message_id, parse_mode='Markdown')
        
        # Отправляем дополнительное сообщение с эмодзи
        bot.send_message(message.chat.id, "🎉🎉🎉 ПОЗДРАВЛЯЕМ! 🎉🎉🎉")
    else:
        result_text = f"😢 Не повезло... 777 не выпало\n\n"
        result_text += f"💰 Потрачено: 50 монет\n"
        result_text += f"💰 Остаток: {user_balance[user_id]}"
        
        bot.edit_message_text(result_text, chat_id=message.chat.id, message_id=spin_msg.message_id)
    
    # Если баланс маленький
    if user_balance[user_id] < 100:
        bot.send_message(message.chat.id, "💡 Баланс маленький! Попроси админа @nokyl пополнить")

print("🎰 Однорукий бандит запущен...")
print(f"👑 Админ: {ADMIN_USERNAME}")
bot.polling(none_stop=True)