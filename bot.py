import discord
import os
from config import Token
from logic import handle_question, handle_voice, handle_discount

intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"{client.user} olarak giriş yapıldı!")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith("!soru"):
        await handle_question(message)

    elif message.content.startswith("!indirim"):
        await handle_discount(message)

    await handle_voice(message)

if __name__ == "__main__":
    client.run(Token)
