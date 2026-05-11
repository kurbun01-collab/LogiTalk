import base64
import io
import threading
import os
from socket import socket, AF_INET, SOCK_STREAM

from customtkinter import *
from tkinter import filedialog, messagebox
from PIL import Image

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        
        self.geometry('500x600')
        self.title("Чат Клієнт")
        self.username = "Artem"
        self.sock = None
        self.connected = False
        
        # Спочатку показуємо вікно підключення
        self.show_connection_dialog()
        
        # Меню
        self.label = None
        self.menu_frame = CTkFrame(self, width=30, height=300)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)
        self.is_show_menu = False
        self.speed_animate_menu = -20
        self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)
        
        # Основне поле чату
        self.chat_field = CTkScrollableFrame(self)
        self.chat_field.place(x=0, y=0)
        
        # Поле введення та кнопки
        self.message_entry = CTkEntry(self, placeholder_text='Введіть повідомлення:', height=40)
        self.message_entry.place(x=0, y=0)
        self.send_button = CTkButton(self, text='>', width=50, height=40, command=self.send_message)
        self.send_button.place(x=0, y=0)
        
        self.open_img_button = CTkButton(self, text='📂', width=50, height=40, command=self.open_image)
        self.open_img_button.place(x=0, y=0)
        
        self.adaptive_ui()
        
        # Додаємо обробник закриття вікна
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def show_connection_dialog(self):
        """Показує діалог підключення до сервера"""
        dialog = CTkToplevel(self)
        dialog.title("Підключення до сервера")
        dialog.geometry("500x450") 
        dialog.transient(self)
        dialog.grab_set()
        
        # Центруємо вікно
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (450 // 2)
        dialog.geometry(f'500x450+{x}+{y}')
        
        # Головний фрейм з відступами
        main_frame = CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        CTkLabel(main_frame, text="🌐 Підключення до чат-сервера", 
                font=("Arial", 22, "bold")).pack(pady=(0, 30))
        
        # IP адреса
        CTkLabel(main_frame, text="IP-адреса сервера:", 
                font=("Arial", 14)).pack(anchor="w", pady=(0, 5))
        ip_entry = CTkEntry(main_frame, placeholder_text="localhost або 192.168.1.100", 
                           width=400, height=40, font=("Arial", 12))
        ip_entry.pack(pady=(0, 20))
        ip_entry.insert(0, "192.168.16.79")
        
        # Порт
        CTkLabel(main_frame, text="Порт:", 
                font=("Arial", 14)).pack(anchor="w", pady=(0, 5))
        port_entry = CTkEntry(main_frame, placeholder_text="8080", 
                             width=400, height=40, font=("Arial", 12))
        port_entry.pack(pady=(0, 20))
        port_entry.insert(0, "8080")
        
        # Ім'я користувача
        CTkLabel(main_frame, text="Ваше ім'я:", 
                font=("Arial", 14)).pack(anchor="w", pady=(0, 5))
        name_entry = CTkEntry(main_frame, placeholder_text="Ваш нікнейм", 
                             width=400, height=40, font=("Arial", 12))
        name_entry.pack(pady=(0, 20))
        name_entry.insert(0, self.username)
        
        # Статус
        status_label = CTkLabel(main_frame, text="", text_color="gray", font=("Arial", 12))
        status_label.pack(pady=(0, 15))
        
        # Кнопка підключення
        def connect():
            ip = ip_entry.get().strip()
            port_str = port_entry.get().strip()
            name = name_entry.get().strip()
            
            if not ip:
                status_label.configure(text="❌ Введіть IP-адресу сервера!", text_color="red")
                return
                
            if not port_str:
                status_label.configure(text="❌ Введіть порт!", text_color="red")
                return
                
            try:
                port = int(port_str)
            except ValueError:
                status_label.configure(text="❌ Порт має бути числом!", text_color="red")
                return
                
            if not name:
                status_label.configure(text="❌ Введіть ваше ім'я!", text_color="red")
                return
                
            status_label.configure(text="🔄 Підключення...", text_color="orange")
            dialog.update()
            
            try:
                self.sock = socket(AF_INET, SOCK_STREAM)
                self.sock.settimeout(5)  # Таймаут підключення 5 секунд
                self.sock.connect((ip, port))
                self.sock.settimeout(None)  # Прибираємо таймаут після підключення
                self.username = name
                self.connected = True
                
                # Надсилаємо привітання
                hello = f"TEXT@{self.username}@🎉 {self.username} приєднався(лась) до чату!\n"
                self.sock.send(hello.encode('utf-8'))
                
                # Запускаємо потік отримання повідомлень
                threading.Thread(target=self.recv_message, daemon=True).start()
                
                # Закриваємо діалог
                dialog.destroy()
                
                # Додаємо повідомлення про успішне підключення
                self.add_message("✅ Підключено до сервера!")
                self.add_message(f"👋 Вітаємо в чаті, {self.username}!")
                
            except socket.timeout:
                status_label.configure(text="❌ Таймаут підключення. Сервер не відповідає!", 
                                     text_color="red")
                self.connected = False
            except ConnectionRefusedError:
                status_label.configure(text="❌ Сервер не запущено! Запустіть server.py", 
                                     text_color="red")
                self.connected = False
            except Exception as e:
                status_label.configure(text=f"❌ Помилка: {str(e)[:40]}", text_color="red")
                self.connected = False
        
        connect_btn = CTkButton(main_frame, text="Підключитися", command=connect, 
                               width=300, height=45, font=("Arial", 14, "bold"))
        connect_btn.pack(pady=(0, 20))
        
        # Інформаційний фрейм
        info_frame = CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=(0, 10))
        
        CTkLabel(info_frame, text="💡 Інформація:", 
                font=("Arial", 13, "bold")).pack(anchor="w", pady=(5, 5))
        CTkLabel(info_frame, text="• Для локального тестування використовуйте: localhost:8080", 
                font=("Arial", 11)).pack(anchor="w", pady=2)
        CTkLabel(info_frame, text="• Якщо сервер не запущено - підключення не відбудеться", 
                font=("Arial", 11), text_color="orange").pack(anchor="w", pady=2)
        CTkLabel(info_frame, text="• Для підключення з іншого комп'ютера використовуйте IP сервера", 
                font=("Arial", 11)).pack(anchor="w", pady=2)
        
        # Додаємо можливість підключення по Enter
        def on_enter(event):
            connect()
        
        ip_entry.bind("<Return>", on_enter)
        port_entry.bind("<Return>", on_enter)
        name_entry.bind("<Return>", on_enter)
    
    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_animate_menu *= -1
            self.btn.configure(text='▶️')
            self.show_menu()
        else:
            self.is_show_menu = True
            self.speed_animate_menu *= -1
            self.btn.configure(text='◀️')
            self.show_menu()
            self.label = CTkLabel(self.menu_frame, text='Налаштування')
            self.label.pack(pady=30)
            CTkLabel(self.menu_frame, text="Ваше ім'я:").pack()
            self.entry = CTkEntry(self.menu_frame, placeholder_text="Новий нік...")
            self.entry.pack(pady=5)
            self.save_button = CTkButton(self.menu_frame, text="Зберегти", command=self.save_name)
            self.save_button.pack(pady=10)
            
            CTkLabel(self.menu_frame, text="Статус:").pack(pady=(20,5))
            status_text = "✅ Підключено" if self.connected else "❌ Не підключено"
            status_color = "green" if self.connected else "red"
            CTkLabel(self.menu_frame, text=status_text, 
                    text_color=status_color, font=("Arial", 12)).pack()
            
            if self.connected:
                CTkLabel(self.menu_frame, text=f"Користувач:", 
                        font=("Arial", 11)).pack(pady=(10,0))
                CTkLabel(self.menu_frame, text=self.username, 
                        font=("Arial", 11, "bold")).pack()
    
    def show_menu(self):
        self.menu_frame.configure(width=self.menu_frame.winfo_width() + self.speed_animate_menu)
        if not self.menu_frame.winfo_width() >= 200 and self.is_show_menu:
            self.after(10, self.show_menu)
        elif self.menu_frame.winfo_width() >= 60 and not self.is_show_menu:
            self.after(10, self.show_menu)
    
    def save_name(self):
        new_name = self.entry.get().strip()
        if new_name and self.connected:
            old_name = self.username
            self.username = new_name
            # Повідомляємо сервер про зміну імені
            msg = f"TEXT@{self.username}@✨ {old_name} змінив(ла) ім'я на {self.username}\n"
            try:
                self.sock.send(msg.encode())
                self.add_message(f"✅ Ваше нове ім'я: {self.username}")
            except:
                self.add_message("❌ Не вдалося змінити ім'я")
        elif not self.connected:
            self.add_message("❌ Немає підключення до сервера!")
    
    def adaptive_ui(self):
        if self.winfo_exists():
            self.menu_frame.configure(height=self.winfo_height())
            self.chat_field.place(x=self.menu_frame.winfo_width())
            self.chat_field.configure(width=self.winfo_width() - self.menu_frame.winfo_width() - 20,
                                     height=self.winfo_height() - 40)
            self.send_button.place(x=self.winfo_width() - 50, y=self.winfo_height() - 40)
            self.message_entry.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
            self.message_entry.configure(
                width=self.winfo_width() - self.menu_frame.winfo_width() - 110)
            self.open_img_button.place(x=self.winfo_width()-105, y=self.send_button.winfo_y())
            
            self.after(50, self.adaptive_ui)
    
    def add_message(self, message, img=None):
        message_frame = CTkFrame(self.chat_field, fg_color='grey')
        message_frame.pack(pady=5, anchor='w')
        wrapleng_size = max(200, self.winfo_width() - self.menu_frame.winfo_width() - 40)
        
        if not img:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                    text_color='white', justify='left', font=("Arial", 12)).pack(padx=10, pady=5)
        else:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                    text_color='white', image=img, compound='top',
                    justify='left', font=("Arial", 12)).pack(padx=10, pady=5)
        
        # Автоматично прокручуємо вниз
        self.chat_field._parent_canvas.yview_moveto(1)
    
    def send_message(self):
        if not self.connected:
            self.add_message("❌ Немає підключення до сервера!")
            return
            
        message = self.message_entry.get()
        if message.strip():
            self.add_message(f"{self.username}: {message}")
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode())
            except:
                self.add_message("❌ Помилка надсилання!")
                self.connected = False
        self.message_entry.delete(0, END)
    
    def recv_message(self):
        buffer = ""
        while self.connected:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk.decode('utf-8', errors='ignore')
                
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:
                break
        
        self.connected = False
        self.add_message("❌ Втрачено підключення до сервера!")
        if self.sock:
            self.sock.close()
    
    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 3)
        msg_type = parts[0]
        
        if msg_type == "TEXT":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                # Не дублюємо власні повідомлення
                if author != self.username:
                    self.add_message(f"{author}: {message}")
        elif msg_type == "IMAGE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                b64_img = parts[3]
                try:
                    img_data = base64.b64decode(b64_img)
                    pil_img = Image.open(io.BytesIO(img_data))
                    ctk_img = CTkImage(pil_img, size=(300, 300))
                    self.add_message(f"{author} надіслав(ла) зображення: {filename}", img=ctk_img)
                except Exception as e:
                    self.add_message(f"Помилка відображення зображення: {e}")
        else:
            self.add_message(line)
    
    def open_image(self):
        if not self.connected:
            self.add_message("❌ Немає підключення до сервера!")
            return
            
        file_name = filedialog.askopenfilename(
            filetypes=[("Зображення", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        if not file_name:
            return
        try:
            with open(file_name, "rb") as f:
                raw = f.read()
            b64_data = base64.b64encode(raw).decode()
            short_name = os.path.basename(file_name)
            data = f"IMAGE@{self.username}@{short_name}@{b64_data}\n"
            self.sock.sendall(data.encode())
            
            # Показуємо в себе
            pil_img = Image.open(file_name)
            ctk_img = CTkImage(pil_img, size=(300, 300))
            self.add_message(f"Ви надіслали зображення: {short_name}", img=ctk_img)
        except Exception as e:
            self.add_message(f"❌ Не вдалося надіслати зображення: {e}")
    
    def on_closing(self):
        if self.connected and self.sock:
            try:
                leave_msg = f"TEXT@{self.username}@👋 {self.username} покинув(ла) чат!\n"
                self.sock.send(leave_msg.encode())
            except:
                pass
            self.sock.close()
        self.destroy()

if __name__ == "__main__":
    win = MainWindow()
    win.mainloop()