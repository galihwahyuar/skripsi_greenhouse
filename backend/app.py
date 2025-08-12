from flask import Flask, jsonify, request, redirect, url_for, render_template, send_from_directory, session
from dotenv import load_dotenv
import os
import pandas as pd
import requests
import smtplib
from email.mime.text import MIMEText
from database import load_sensor_data
from preprocessing import remove_outliers
import psycopg2 

# Inisialisasi Flask
app = Flask(__name__)
app.secret_key = "secret_kuat"
load_dotenv()  # Load variabel dari .env

# ==============================
# 🔐 Autentikasi & Navigasi
# ==============================

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'admin' and password == 'admin123':
            session['logged_in'] = True
            session['username'] = username
            return redirect('/dashboard')
        else:
            error = 'Username atau password salah.'
    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    return send_from_directory('../frontend', 'index.html')

@app.route('/pedoman.html')
def pedoman():
    if not session.get('logged_in'):
        return redirect('/login')
    return send_from_directory('../frontend', 'pedoman.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# ==============================
# 📤 Notifikasi
# ==============================

def send_telegram_message(message):
    token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    url = f"https://api.telegram.org/bot7576182315:AAHQ9K6hBRX-xDuNLcoeVq-tYui5rF7o9YQ/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    try:
        response = requests.post(url, data=payload)
        print("✅ Telegram terkirim:", response.json())
    except Exception as e:
        print("❌ Gagal kirim Telegram:", e)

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



@app.route('/api/prediksi-per-bed', methods=['GET'])
def prediksi_per_bed():
    try:
        sensor_ids = [2, 3]
        results = {}

        for sensor_id in sensor_ids:
            raw_df = load_sensor_data(sensor_id=[sensor_id])
            df_clean = raw_df.dropna()
            df_no_outliers = remove_outliers(df_clean, ['temperature', 'humidity', 'conductivity'])

            latest = df_no_outliers.sort_values(by='created_at', ascending=False).head(1).iloc[0]

            created_at = pd.to_datetime(latest['created_at']).strftime('%d-%m-%Y %H:%M')
            suhu = round(latest['soil_temperature'], 1)
            kelembaban = round(latest['soil_humidity'], 1)
            konduktivitas = round(latest['soil_conductivity'])

            if konduktivitas < 400:
                status = "Perlu disiram"
                narasi = "Kelembaban menurun & konduktivitas meningkat, tanaman kekurangan air"
            elif konduktivitas <= 1200:
                status = "Cukup air"
                narasi = "Tanaman berada dalam kondisi cukup air"
            else:
                status = "Terlalu lembab"
                narasi = "Kelembaban berlebih, hentikan penyiraman"

            results[f"sensor_{sensor_id}"] = {
                "waktu": created_at,
                "suhu": suhu,
                "kelembaban": kelembaban,
                "konduktivitas": konduktivitas,
                "status": status,
                "narasi": narasi
            }

        return jsonify(results)

    except Exception as e:
        return jsonify({
            "error": str(e)
        })


# ==============================
# 🌱 API Budidaya
# ==============================

@app.route('/budidaya', methods=['GET'])
def get_budidaya_guideline():
    try:
        raw_df = load_sensor_data(sensor_id=[2])
        df_clean = raw_df.dropna(subset=['soil_temperature', 'soil_humidity', 'soil_conductivity'])
        df_no_outliers = remove_outliers(df_clean, ['soil_temperature', 'soil_humidity', 'soil_conductivity'])
        df_clean = df_no_outliers.reset_index(drop=True)
        df_clean['hari_ke'] = df_clean.index + 1

        fase_dict = {
            'Hari 1–7 (Penanaman Bibit)': df_clean[df_clean['hari_ke'] <= 7],
            'Hari 8–20 (Pertumbuhan Vegetatif)': df_clean[(df_clean['hari_ke'] > 7) & (df_clean['hari_ke'] <= 20)],
            'Hari 21–30 (Pembentukan Bunga)': df_clean[(df_clean['hari_ke'] > 20) & (df_clean['hari_ke'] <= 30)],
            'Hari 31–60 (Pematangan Buah)': df_clean[(df_clean['hari_ke'] > 30) & (df_clean['hari_ke'] <= 60)],
            'Hari 61+ (Panen)': df_clean[df_clean['hari_ke'] > 60]
        }

        IDEAL = {
            "Hari 1–7 (Penanaman Bibit)": {"soil_temperature": [22, 26], "soil_humidity": [70, 85], "soil_conductivity": [400, 800]},
            "Hari 8–20 (Pertumbuhan Vegetatif)": {"soil_temperature": [23, 28], "soil_humidity": [65, 80], "soil_conductivity": [500, 1000]},
            "Hari 21–30 (Pembentukan Bunga)": {"soil_temperature": [24, 28], "soil_humidity": [60, 75], "soil_conductivity": [600, 1100]},
            "Hari 31–60 (Pematangan Buah)": {"soil_temperature": [24, 30], "soil_humidity": [60, 75], "soil_conductivity": [700, 1200]},
            "Hari 61+ (Panen)": {"soil_temperature": [22, 28], "soil_humidity": [65, 80], "soil_conductivity": [600, 1000]}
        }

        output = []
        for fase, data in fase_dict.items():
            if data.empty:
                continue

            suhu = round(data['soil_temperature'].mean(), 1)
            kelembaban = round(data['soil_humidity'].mean(), 1)
            konduktivitas = round(data['soil_conductivity'].mean())

            ideal = IDEAL[fase]
            analisis = []

            # Evaluasi suhu
            if suhu < ideal['soil_temperature'][0]:
                analisis.append("❄️ Suhu terlalu rendah, pertumbuhan bisa terhambat.")
            elif suhu > ideal['soil_temperature'][1]:
                analisis.append("🔥 Suhu terlalu tinggi, dapat memicu stres pada tanaman.")
            else:
                analisis.append("✅ Suhu tanah sesuai untuk fase ini.")

            # Evaluasi kelembaban
            if kelembaban < ideal['soil_humidity'][0]:
                analisis.append("💧 Kelembaban rendah, tingkatkan penyiraman.")
            elif kelembaban > ideal['soil_humidity'][1]:
                analisis.append("⚠️ Kelembaban tinggi berpotensi picu penyakit.")
            else:
                analisis.append("✅ Kelembaban ideal, mendukung pertumbuhan.")

            # Evaluasi konduktivitas
            if konduktivitas < ideal['soil_conductivity'][0]:
                analisis.append("🌿 Nutrisi kurang. Tambahkan pupuk.")
            elif konduktivitas > ideal['soil_conductivity'][1]:
                analisis.append("🧂 Nutrisi berlebih. Lakukan flushing.")
            else:
                analisis.append("✅ Nutrisi tanah ideal.")

            output.append({
                "fase": fase,
                "temperature": suhu,
                "humidity": kelembaban,
                "conductivity": konduktivitas,
                "rekomendasi": analisis
            })

        return jsonify(output)

    except Exception as e:
        return jsonify({"error": str(e)})



    
    

# ==============================
# 📡 API Realtime Monitoring
# ==============================

@app.route('/data', methods=['GET'])
def get_data():
    raw_df = load_sensor_data(sensor_id=[2,3])
    df_clean = raw_df.dropna()
    df_no_outliers = remove_outliers(df_clean, ['temperature', 'humidity', 'conductivity'])
    latest = df_no_outliers.head(1).squeeze()

    sc = latest['soil_conductivity']
    if sc < 400:
        status = "🌱 Perlu disiram"
    elif sc <= 1200:
        status = "✅ Cukup air"
    else:
        status = "⚠️ Terlalu lembab, hentikan penyiraman"

    message = f"""📡 Greenhouse Monitoring:

• Suhu Tanah: {latest['soil_temperature']} °C
• Kelembaban: {latest['soil_humidity']} %
• Konduktivitas: {sc} uS/cm
• Prediksi: {status}
"""
    send_telegram_message(message)
    send_email_notification("🌱 Notifikasi Penyiraman", message)

    limit = request.args.get('limit', default=100, type=int)
    df_preview = df_no_outliers.head(limit)
    return jsonify(df_preview.to_dict(orient='records'))

# ==============================
# 🚀 Jalankan Server
# ==============================

@app.route('/api/prediksi-penyiraman', methods=['GET'])
def prediksi_penyiraman():
    plant = request.args.get("plant")  # ex: npk1
    try:
        df = load_sensor_data_by_plant(plant, limit=1)
        latest = df.iloc[0][['temperature', 'humidity', 'conductivity']].values.reshape(1, -1)

        model = joblib.load(f"model_{plant}.pkl")
        pred = model.predict(latest)[0]

        status = "Perlu Disiram" if pred == 1 else "Cukup"
        return jsonify({"plant": plant, "status": status})
    except Exception as e:
        return jsonify({"error": str(e)})


@app.route('/api/tren-8jam', methods=['GET'])
def tren_8jam():
    sensor_id = request.args.get("sensor_id", default=2, type=int)
    try:
        df = load_sensor_data(sensor_id=sensor_id, limit=5000)
        df = df.dropna(subset=['soil_temperature', 'soil_humidity', 'soil_conductivity'])
        df['created_at'] = pd.to_datetime(df['created_at'])

        # ⏱ Grup per 8 jam
        df['interval_8h'] = df['created_at'].dt.floor('8H')

        summary = df.groupby('interval_8h').agg({
            'soil_temperature': 'mean',
            'soil_humidity': 'mean',
            'soil_conductivity': 'mean'
        }).reset_index()

        summary = summary.sort_values('interval_8h').tail(8)  # ambil 8 titik terbaru
        summary['soil_temperature'] = summary['soil_temperature'].round(1)
        summary['soil_humidity'] = summary['soil_humidity'].round(1)
        summary['soil_conductivity'] = summary['soil_conductivity'].round()
        summary['interval_label'] = summary['interval_8h'].dt.strftime('%d-%m %H:%M')

        print(summary[['interval_label', 'soil_temperature']])  # debug

        return jsonify(summary.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)})



# ==============================
# 🚀 Jalankan Server
# ==============================

@app.route('/api/sensors', methods=['GET'])
def sensors():
    sensor_id = request.args.get("sensor_id", default=2, type=int)
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=6543,
            database="sf_main_db",
            user="sf_backend",
            password="agrilink_be"
        )

        query = """
            SELECT created_at,
                (payload->>'soilTemperature')::float AS soil_temperature,
                (payload->>'soilHumidity')::float AS soil_humidity,
                (payload->>'soilConductivity')::float AS soil_conductivity
            FROM sensor_readings
            WHERE sensor_id = %s
              AND created_at >= NOW() - INTERVAL '7 days'
            ORDER BY created_at DESC
        """

        df = pd.read_sql(query, conn, params=(sensor_id,))
        conn.close()

        df["created_at"] = pd.to_datetime(df["created_at"])
        df = df.dropna()

        print("JML DATA:", df.shape)
        print("WAKTU:", df["created_at"].min(), "->", df["created_at"].max())

        df["interval_8h"] = df["created_at"].dt.floor("8H")
        df_resampled = df.groupby("interval_8h").agg({
            "soil_temperature": "mean",
            "soil_humidity": "mean",
            "soil_conductivity": "mean"
        }).reset_index()

        df_resampled["interval_label"] = df_resampled["interval_8h"].dt.strftime("%d-%m %H:%M")
        df_resampled = df_resampled.round({
            "soil_temperature": 1,
            "soil_humidity": 1,
            "soil_conductivity": 0
        })

        return jsonify(df_resampled.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
