import matplotlib.pyplot as plt

def plot_interval_summary(summary_df):
    plt.figure(figsize=(12, 5))
    plt.plot(summary_df['interval_8h'], summary_df['siram (1)'], marker='o', label='Jumlah Siram')
    plt.plot(summary_df['interval_8h'], summary_df['tidak disiram (0)'], marker='x', linestyle='--', label='Jumlah Tidak Disiram')
    plt.title("Jumlah Prediksi Penyiraman per Interval 8 Jam")
    plt.xlabel("Interval Waktu")
    plt.ylabel("Jumlah")
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.show()