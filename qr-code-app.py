import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import qrcode

WINDOW_TITLE = "Генератор QR-кода"
OUTPUT_FILENAME = "generated_qr.png"

class QRGeneratorApp:
    def __init__(self, master):
        self.master = master
        master.title(WINDOW_TITLE)

        self.logo_path = tk.StringVar(master, value="")
        self.logo_label = tk.Label(master, textvariable=self.logo_path, wraplength=400)
        self.logo_label.pack(pady=5)
        
        self.logo_button = tk.Button(master, text="Выбрать лого (PNG/JPG)", command=self.select_logo)
        self.logo_button.pack(pady=5)

        # хранения ссылки на текущий QR-код 
        self.qr_photo = None
        self.current_qr_data = None

        # поле для ввода данных
        self.label = tk.Label(master, text="Введите текст или ссылку:")
        self.label.pack(pady=10)

        self.data_entry = tk.Entry(master, width=50)
        self.data_entry.pack(pady=5, padx=20)

        self.data_entry.bind('<Control-v>', lambda e: e.widget.event_generate('<<Paste>>'))
        self.data_entry.bind('<Control-c>', lambda e: e.widget.event_generate('<<Copy>>'))
        
        self.data_entry.insert(0, "https://ваша ссыылка")
        
        # кнопка для генерации 
        self.generate_button = tk.Button(master, text="Сгенерировать QR-код", command=self.generate_qr)
        self.generate_button.pack(pady=10)

        # область для отображения QR-кода
        self.canvas = tk.Canvas(master, width=300, height=300, bg='white')
        self.canvas.pack(pady=15)

        # кнопка для сохранения (после генерации)
        self.save_button = tk.Button(master, text="Сохранить как...", command=self.save_qr, state=tk.DISABLED)
        self.save_button.pack(pady=10)

        self.generate_qr()

    def select_logo(self):
        filepath = filedialog.askopenfilename(
            title="Выберите файл логотипа",
            filetypes=(("Image files", "*.png;*.jpg;*.jpeg"), ("All files", "*.*"))
        )
        if filepath:
            self.logo_path.set(filepath)
            self.generate_qr() 
    
    def generate_qr(self):
        """Функция для генерации, вставки логотипа и отображения QR-кода."""
        data = self.data_entry.get()
        logo_file = self.logo_path.get()
        
        if not data:
            messagebox.showerror("Ошибка", "Пожалуйста, введите данные для QR-кода.")
            return

        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H, 
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            qr_img = qr.make_image(fill_color="black", back_color="white").convert('RGBA')

            if logo_file:
                try:
                    logo = Image.open(logo_file).convert("RGBA")
                    qr_width, qr_height = qr_img.size
                    
                    max_logo_size = qr_height // 3

                    logo_width, logo_height = logo.size
                    scale = min(max_logo_size / logo_width, max_logo_size / logo_height)
                    
                    new_width = int(logo_width * scale)
                    new_height = int(logo_height * scale)
                    
                    logo = logo.resize((new_width, new_height), Image.LANCZOS)
                    
                    pos_x = (qr_width - new_width) // 2
                    pos_y = (qr_height - new_height) // 2
                    
                    qr_img.paste(logo, (pos_x, pos_y), mask=logo)
                    
                except FileNotFoundError:
                    messagebox.showwarning("Внимание", f"Файл логотипа не найден: {logo_file}")
                except Exception as logo_e:
                    messagebox.showerror("Ошибка логотипа", f"Не удалось обработать логотип: {logo_e}")

            self.current_qr_data = qr_img

            display_size = 300
            img_resized = qr_img.resize((display_size, display_size), Image.LANCZOS)

            self.qr_photo = ImageTk.PhotoImage(img_resized)
            self.canvas.delete("all")
            self.canvas.create_image(display_size//2, display_size//2, image=self.qr_photo)
            
            self.save_button.config(state=tk.NORMAL)

        except Exception as e:
            messagebox.showerror("Ошибка генерации", f"Произошла ошибка: {e}")
            self.save_button.config(state=tk.DISABLED)
        
    def save_qr(self):
        # функция для сохранения сгенерированного QR-кода в файл
        if not self.current_qr_data:
            messagebox.showerror("Ошибка", "Сначала сгенерируйте QR-код.")
            return

        # открытие диалогового окна для выбора места сохранения
        f = filedialog.asksaveasfile(
            mode='w',
            defaultextension=".png",
            filetypes=(("PNG files", "*.png"), ("All files", "*.*")),
            initialfile=OUTPUT_FILENAME
        )

        if f is None: # пользователь отменил сохранение
            return
        
        filepath = f.name
        
        try:
            self.current_qr_data.save(filepath)
            messagebox.showinfo("Сохранение", f"QR-код успешно сохранен в файл:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить файл: {e}")
        finally:
            f.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = QRGeneratorApp(root)
    root.mainloop()