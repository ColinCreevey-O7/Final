import os
import json
import sqlite3
import discord
from datetime import datetime, timedelta
import random

# ---------------------- DOSYA YOLLARI ----------------------
base_path = os.path.dirname(os.path.abspath(__file__))
faq_file = os.path.join(base_path, "data", "faq.json")
db_path = os.path.join(base_path, "database")
if not os.path.exists(db_path):
    os.makedirs(db_path)
db_file = os.path.join(db_path, "sorular.db")

# ---------------------- SSS VERİSİ ----------------------
with open(faq_file, "r", encoding="utf-8") as f:
    faq = json.load(f)

# ---------------------- VERİTABANI ----------------------
conn = sqlite3.connect(db_file)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS sorular (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici TEXT,
    soru TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS indirimler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici TEXT,
    son_kullanim TEXT
)
""")

conn.commit()

# ---------------------- SSS SORU İŞLEME ----------------------
async def handle_question(message):
    soru = message.content[6:].strip().lower()
    c.execute("INSERT INTO sorular (kullanici, soru) VALUES (?, ?)", (str(message.author), soru))
    conn.commit()

    if soru in faq:
        embed = discord.Embed(
            title="SSS Cevabı",
            description=faq[soru],
            color=discord.Color.green()
        )
        await message.channel.send(embed=embed)
    else:
        embed = discord.Embed(
            title="Uzman Yardımı",
            description="Bu soruyu uzman ekibimize yönlendirdik.",
            color=discord.Color.orange()
        )
        await message.channel.send(embed=embed)

        programci = discord.utils.get(message.guild.roles, name="Programcı")
        satis = discord.utils.get(message.guild.roles, name="Satış")

        if programci:
            await message.channel.send(f"{programci.mention} Bu soruya bakabilir misiniz: {soru}")
        if satis:
            await message.channel.send(f"{satis.mention} Bu soruya bakabilir misiniz: {soru}")

# ---------------------- SESLİ MESAJ İŞLEME ----------------------
async def handle_voice(message):
    if message.attachments:
        for attachment in message.attachments:
            if attachment.filename.endswith((".mp3", ".wav", ".ogg")):
                await message.channel.send("Sesli mesajınızı aldık, en kısa sürede yanıtlanacak!")

# ---------------------- İNDİRİM KODU ----------------------
async def handle_discount(message):
    kullanici = str(message.author.id)

    # Kullanıcının son kullanımını al
    c.execute("SELECT son_kullanim FROM indirimler WHERE kullanici = ?", (kullanici,))
    row = c.fetchone()
    now = datetime.now()

    if row:
        son_kullanim = datetime.fromisoformat(row[0])
        if now - son_kullanim < timedelta(days=1):
            kalan = timedelta(days=1) - (now - son_kullanim)
            saat = kalan.seconds // 3600
            dakika = (kalan.seconds % 3600) // 60
            embed = discord.Embed(
                title="⏳ Bekleme Süresi",
                description=f"Yeni indirim kodu alabilmen için {saat} saat {dakika} dakika beklemelisin.",
                color=discord.Color.red()
            )
            await message.channel.send(embed=embed)
            return
        # Güncelle
        c.execute("UPDATE indirimler SET son_kullanim = ? WHERE kullanici = ?", (now.isoformat(), kullanici))
    else:
        # İlk defa alıyorsa ekle
        c.execute("INSERT INTO indirimler (kullanici, son_kullanim) VALUES (?, ?)", (kullanici, now.isoformat()))

    conn.commit()

    # Kod üret
    kodlar = ["SAVE10", "WELCOME15", "DISCOUNT20", "FIRSTBUY5"]
    secilen = random.choice(kodlar)

    embed = discord.Embed(
        title="🎁 İndirim Kodu",
        description=f"Sana özel indirim kodun: **{secilen}**",
        color=discord.Color.blue()
    )
    await message.channel.send(embed=embed)
