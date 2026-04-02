import telebot
import openai
import os
from flask import Flask
from threading import Thread

BOT_TOKEN = os.getenv("8732159755:AAHQz_bOV1AL7nt3eRbLLJVsQbHTRFtLOxw")
OPENAI_API_KEY = os.getenv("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")

OWNER_NAME = "@Hexh4ckerOFC"
BOT_NAME = "@HexAIOfficial_bot"

bot = telebot.TeleBot(BOT_TOKEN)
openai.api_key = OPENAI_API_KEY

# Memory
user_memory = {}

# Web server (for uptime)
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = Thread(target=run)
    t.start()

keep_alive()

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message,
f"""🤖 {BOT_NAME} Activated!

Hey {message.from_user.first_name} 👋  
I am your AI assistant (like ChatGPT 😄)

Ask me anything 💬

👑 Owner: {OWNER_NAME}
""")

@bot.message_handler(commands=['reset'])
def reset(message):
    user_memory.pop(message.from_user.id, None)
    bot.reply_to(message, "🧠 Memory cleared!")

@bot.message_handler(func=lambda message: True)
def chat(message):
    user_id = message.from_user.id
    text = message.text

    bot.send_chat_action(message.chat.id, 'typing')

    if user_id not in user_memory:
        user_memory[user_id] = []

    user_memory[user_id].append({"role": "user", "content": text})

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": f"You are {BOT_NAME}, created by {OWNER_NAME}. You behave like ChatGPT: smart, helpful, friendly."
                },
                *user_memory[user_id][-12:]
            ]
        )

        reply = response['choices'][0]['message']['content']

        user_memory[user_id].append({"role": "assistant", "content": reply})

        bot.reply_to(message, reply)

    except Exception as e:
        bot.reply_to(message, f"⚠️ Error: {e}")

print("Bot running...")
bot.infinity_polling()
