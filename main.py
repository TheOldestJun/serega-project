import pandas as pd
import numpy as np
import sys
from scipy.fft import fft, ifft, fftfreq


# Проверяем, был ли передан файл как аргумент
if len(sys.argv) > 1:
    # sys.argv[1] будет содержать полный путь к перетянутому файлу
    input_file = sys.argv[1]


    low_cut = float(input("Введіть нижню межу фільтрації, Гц: "))
    high_cut = float(input("Введіть верхню межу фільтрації, Гц: "))

    output_file = f"accel_filtered_{low_cut}Hz-{high_cut}Hz.xlsx"

# === Читаємо дані ===
    df = pd.read_excel(input_file)

# === Обробка даних ===

# Конвертуємо час у секунди від початку
    time_strings = df['time'].astype(str)
    time_sec = []
    for t in time_strings:
        date_part, time_part = t.split(" ")
        hh, mm, ss, ms = time_part.split(":")
        total_seconds = int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000
        time_sec.append(total_seconds)
    time_sec = np.array(time_sec)

# Частота дискретизації
    dt = np.median(np.diff(time_sec))
    fs = 1 / dt
    print(f"Частота дискретизації: {fs:.2f} Гц")

# === Фільтрація для кожної осі ===
    df_filtered = df.copy()

    for axis in ['AccX(g)', 'AccY(g)', 'AccZ(g)']:
        signal = df[axis].values
        N = len(signal)

    # FFT
        fft_values = fft(signal)
        freqs = fftfreq(N, d=dt)

    # Маска для збереження потрібних частот
        mask = (np.abs(freqs) >= low_cut) & (np.abs(freqs) <= high_cut)
        fft_values_filtered = fft_values * mask

    # Зворотне FFT
        filtered_signal = np.real(ifft(fft_values_filtered))

        df_filtered[axis + '_filtered'] = filtered_signal

# === Збереження результату ===
    df_filtered.to_excel(output_file, index=False)
    print(f"Файл збережено як: {output_file}")
else:
    # Если файл не был передан (например, если вы просто запустили exe)
    print("Пожалуйста, перетяните файл на значок программы для обработки.")
    input("Нажмите Enter для выхода...")
