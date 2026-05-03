import telebot
import os
import json
import time

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

ADMINS = [12345678]  # ← вставь свой Telegram ID

# загрузка базы
try:
    with open("data.json", "r") as f:
        data = json.load(f)
except:
    data = {"credits": {}, "requests": {}}

def save():
    with open("data.json", "w") as f:
        json.dump(data, f)

# 📄 заявка
@bot.message_handler(commands=['credit'])
def credit(message):
    user = str(message.from_user.id)
    args = message.text.split()

    if len(args) < 3:
        bot.reply_to(message, "Пример: /credit 1000000 7")
        return

    amount = int(args[1])
    days = int(args[2])

    data["requests"][user] = {
        "amount": amount,
        "days": days
    }
    save()

    bot.reply_to(message, "📄 Заявка отправлена")

    for admin in ADMINS:
        bot.send_message(admin,
            f"📩 Заявка\nID: {user}\nСумма: {amount}\nСрок: {days}\n\n/approve {user}\n/deny {user}"
        )

# ✅ одобрение
@bot.message_handler(commands=['approve'])
def approve(message):
    if message.from_user.id not in ADMINS:
        return

    user = message.text.split()[1]

    req = data["requests"][user]

    percent = 0.10
    total = int(req["amount"] * (1 + percent))
    payment = total // req["days"]

    data["credits"][user] = {
        "total": total,
        "payment": payment,
        "last_pay": time.time()
    }

    del data["requests"][user]
    save()

    bot.send_message(user,
        f"🏦 Кредит одобрен\nДолг: {total}\nПлатёж: {payment}/день"
    )

# ❌ отказ
@bot.message_handler(commands=['deny'])
def deny(message):
    if message.from_user.id not in ADMINS:
        return

    user = message.text.split()[1]

    if user in data["requests"]:
        del data["requests"][user]
        save()

    bot.send_message(user, "❌ Отказ")

# 📊 долг
@bot.message_handler(commands=['mycredit'])
def mycredit(message):
    user = str(message.from_user.id)

    if user not in data["credits"]:
        bot.reply_to(message, "Нет кредита")
        return

    c = data["credits"][user]

    bot.reply_to(message,
        f"📊 Долг: {c['total']}\nПлатёж: {c['payment']}"
    )

# 💳 оплата
@bot.message_handler(commands=['pay'])
def pay(message):
    user = str(message.from_user.id)
    args = message.text.split()

    if user not in data["credits"]:
        bot.reply_to(message, "Нет кредита")
        return

    amount = int(args[1])

    data["credits"][user]["total"] -= amount
    save()

    bot.reply_to(message, f"Осталось: {data['credits'][user]['total']}")

# 🤖 авто-ответ
@bot.message_handler(func=lambda m: True)
def auto(m):
    text = m.text.lower()

    if "кредит" in text:
        bot.reply_to(m, "📄 /credit сумма дни")
    elif "банк" in text:
        bot.reply_to(m, "🏦 РП банк работает")
    else:
        bot.reply_to(m, "Напиши /credit")

bot.polling()
