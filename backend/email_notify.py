import smtplib
from email.mime.text import MIMEText

sender = "galihwahyuarofah@gmail.com"
receiver = "wahyuuarofah@gmail.com"
app_password = "zasrbghocarcndep"  # App password Gmail

subject = "🌱 Notifikasi Penyiraman"
body = "Tanaman Anda butuh disiram hari ini berdasarkan prediksi sistem."

msg = MIMEText(body)
msg["Subject"] = subject
msg["From"] = sender
msg["To"] = receiver

try:
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, app_password)
        server.send_message(msg)
    print("✅ Email berhasil dikirim!")
except Exception as e:
    print("❌ Gagal mengirim email:", e)
