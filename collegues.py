import telebot
import os
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

TOKEN = os.environ["BOT_TOKEN"]
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['all'])
def mention_all(message):
    chat_id = message.chat.id
    bot_id = bot.get_me().id
    members = bot.get_chat_administrators(chat_id)  

    mentions = []
    count = 0  

    for member in members:
        user = member.user
        if user.id == bot_id:  
            continue
        if user.username and count < 7:
            mentions.append(f"`@{user.username}`")  
            count += 1
        else:
            mentions.append(f"[{user.first_name}](tg://user?id={user.id})")
    text = "🔔 " + " ".join(mentions)
    bot.send_message(chat_id, text, parse_mode="Markdown")
# bot.polling()

@bot.message_handler(commands=['remind'])
def create_reminder(message):
    bot.reply_to(message, "Пожалуйста, напиши все СТРОГО в этом формате\nдень месяц час:минута текст\nПример: 01 01 11:11 выйти на пф")

@bot.message_handler(func=lambda m: True)
def set_reminder(message):
    try:
        parts = message.text.split(" ", 4)
        day = int(parts[0])
        month = int(parts[1])
        timepart = parts[2]
        hour, minute = map(int, timepart.split(":"))
        text = parts[3]
        
        now = datetime.now
        year = now.year
        remind_time = datetime(year, month, day, hour, minute)
        
        scheduler.add_job(send_reminder, 'date', run_date=remind_time, args=[message.chat.id, message.from_user.id, text])

        bot.reply_to(message, f"Напоминание установлено на {day}.{month} в {hour:02d}:{minute:02d}")
    
    except Exception as e:
        bot.reply_to(message, "Неверный формат, коллега")
    
def send_reminder(chat_id, user_id, text):
    notification = f"[Напоминание для тебя](tg:://user?id={user_id})"
    bot.send_message(chat_id, f"🔔 {notification}\n{text}", parse_mode="Markdown")