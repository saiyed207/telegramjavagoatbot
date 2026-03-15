import os
import threading
from flask import Flask
import telebot
from openai import OpenAI

# 1. Load environment variables securely
BOT_TOKEN = os.environ.get("BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")

if not BOT_TOKEN or not HF_TOKEN:
    raise ValueError("Missing BOT_TOKEN or HF_TOKEN environment variables!")

# 2. Initialize Telegram Bot and OpenAI Client (pointing to HF Router)
bot = telebot.TeleBot(BOT_TOKEN)
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

# 3. Initialize Flask app (Required by Render to keep the service alive)
app = Flask(__name__)

@app.route('/')
def health_check():
    return "Bot is running beautifully!"

# 4. Handle Telegram Messages
@bot.message_handler(func=lambda message: True)
def handle_chat(message):
    try:
        # Show "typing..." status in Telegram
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Call the DeepSeek model via Hugging Face Router
        response = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {"role": "user", "content": message.text}
            ]
        )
        
        # Extract the reply and send it back to the user
        reply_text = response.choices[0].message.content
        bot.reply_to(message, reply_text)
        
    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Sorry, I ran into an error processing your request.")

# 5. Function to run the Telegram bot polling
def run_bot():
    print("Starting Telegram Bot...")
    bot.infinity_polling()

if __name__ == "__main__":
    # Run the Telegram bot in a background thread
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()
    
    # Run the Flask server on the main thread so Render detects the port bind
    port = int(os.environ.get("PORT", 10000))
    print(f"Starting web server on port {port}...")
    app.run(host="0.0.0.0", port=port)
