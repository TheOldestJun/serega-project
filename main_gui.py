import pandas as pd
import numpy as np
import sys
from scipy.fft import fft, ifft, fftfreq
import tkinter as tk
from tkinter import simpledialog, messagebox

def process_file(input_file, low_cut, high_cut):
    # ... (вся ваша логика обработки файла) ...
    output_file = f"accel_filtered_{low_cut}Hz-{high_cut}Hz.xlsx"
    
    try:
        df = pd.read_excel(input_file)
    except FileNotFoundError:
        messagebox.showerror("Ошибка", f"Файл не найден: {input_file}")
        return

    # Ваш код обработки данных
    time_strings = df['time'].astype(str)
    time_sec = []
    for t in time_strings:
        date_part, time_part = t.split(" ")
        hh, mm, ss, ms = time_part.split(":")
        total_seconds = int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000
        time_sec.append(total_seconds)
    time_sec = np.array(time_sec)
    dt = np.median(np.diff(time_sec))
    fs = 1 / dt
    messagebox.showinfo("Информация", f"Частота дискретизации: {fs:.2f} Гц")

    # Остальной код фильтрации
    df_filtered = df.copy()
    for axis in ['AccX(g)', 'AccY(g)', 'AccZ(g)']:
        signal = df[axis].values
        N = len(signal)
        fft_values = fft(signal)
        freqs = fftfreq(N, d=dt)
        mask = (np.abs(freqs) >= low_cut) & (np.abs(freqs) <= high_cut)
        fft_values_filtered = fft_values * mask
        filtered_signal = np.real(ifft(fft_values_filtered))
        df_filtered[axis + '_filtered'] = filtered_signal

    df_filtered.to_excel(output_file, index=False)
    messagebox.showinfo("Готово", f"Файл сохранен как: {output_file}")


def main():
    root = tk.Tk()
    root.withdraw()  # Скрыть главное окно
    
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        
        try:
            low_cut = simpledialog.askfloat("Параметры фильтра", "Введите нижнюю границу фильтрации, Гц:")
            if low_cut is None: return # Пользователь нажал Отмена
            high_cut = simpledialog.askfloat("Параметры фильтра", "Введите верхнюю границу фильтрации, Гц:")
            if high_cut is None: return # Пользователь нажал Отмена
            
            process_file(input_file, low_cut, high_cut)
            
        except (ValueError, TypeError):
            messagebox.showerror("Ошибка", "Некорректные значения. Пожалуйста, введите числа.")
            
    else:
        messagebox.showinfo("Использование", "Пожалуйста, перетяните файл на значок программы.")

if __name__ == '__main__':
    main()