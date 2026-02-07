import os
import discord
import asyncio
from discord.ext import tasks
from flask import Flask
from threading import Thread

# --- Веб-сервер для UptimeRobot ---
app = Flask('')
@app.route('/')
def home(): return "Бот в сети!"

def run(): app.run(host='0.0.0.0', port=8080)
def keep_alive(): Thread(target=run).start()

# --- Логика селф-бота ---
TOKEN = os.getenv("DISCORD_TOKEN") # Берем из секретов
TARGET_CHANNEL_ID = int(os.getenv("CHANNEL_ID")) # Берем из секретов

class MyClient(discord.Client):
    async def on_ready(self):
        print(f'Зашел как {self.user}')
        self.stay_in_voice.start() # Запускаем доджер

    @tasks.loop(seconds=30) # Проверка каждые 30 секунд
    async def stay_in_voice(self):
        channel = self.get_channel(TARGET_CHANNEL_ID)
        if not channel:
            print("Канал не найден, проверь ID")
            return

        # Проверяем, подключены ли мы
        guild = channel.guild
        voice_client = discord.utils.get(self.voice_clients, guild=guild)

        if not voice_client:
            # Если вообще не в войсе — заходим
            print("Захожу в канал...")
            await channel.connect()
        elif voice_client.channel.id != TARGET_CHANNEL_ID:
            # Если перекинули в другой канал (АФК) — переходим обратно
            print("Меня перекинули! Возвращаюсь...")
            await voice_client.move_to(channel)

keep_alive()
client = MyClient()
client.run(TOKEN, log_handler=None)