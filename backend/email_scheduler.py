import os
import smtplib
import requests
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Load file .env
load_dotenv()

# 🔁 Kirim ke Telegram
def send_telegram_message(message):
    token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    try:
        response = requests.post(url, data=payload)
        print("✅ Telegram terkirim:", response.json())
    except Exception as e:
        print("❌ Gagal kirim Telegram:", e)

# ✉️ Kirim Email
def send_email_notification(subject, body):
    sender = os.getenv("EMAIL_SENDER")
    receiver = os.getenv("EMAIL_RECEIVER")
    app_password = os.getenv("EMAIL_APP_PASSWORD")

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, app_password)
            server.send_message(msg)
        print("✅ Email terkirim!")
    except Exception as e:
        print("❌ Gagal kirim Email:", e)

# 🧪 Kirim keduanya sekaligus
def kirim_laporan():
    subject = "🌿 Laporan Otomatis Greenhouse"
    body = "Ini adalah laporan otomatis yang dikirim setiap 8 jam dari Plant Assistant."

    # Kirim email
    send_email_notification(subject, body)

    # Kirim Telegram
    send_telegram_message(body)

# 🚀 Eksekusi
kirim_laporan()
