python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message

app = Flask(__name__)

# Config Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://username:password@localhost/dbname'
db = SQLAlchemy(app)

# Config Email
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'youremail@gmail.com'
app.config['MAIL_PASSWORD'] = 'your-email-password-or-app-password'
mail = Mail(app)


#### c. Contoh Model dan Fungsi Kirim Email

python
class Notifikasi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    pesan = db.Column(db.String(500), nullable=False)
    status_kirim = db.Column(db.Boolean, default=False)

@app.route('/kirim-notifikasi')
def kirim_notifikasi():
    notifs = Notifikasi.query.filter_by(status_kirim=False).all()
    for notif in notifs:
        msg = Message("Notifikasi Sistem", sender='youremail@gmail.com', recipients=[notif.email])
        msg.body = notif.pesan
        try:
            mail.send(msg)
            notif.status_kirim = True
        except Exception as e:
            print(f"Gagal mengirim ke {notif.email}: {str(e)}")
    db.session.commit()
    return "Notifikasi dikirim!"