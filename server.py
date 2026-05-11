import socket
import threading
import os
from datetime import datetime

class ChatServer:
    def __init__(self, host='0.0.0.0', port=8080):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.clients = []
        self.usernames = {}
        self.running = True
        
    def start(self):
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            print("=" * 60)
            print("🌟 ЧАТ СЕРВЕР v1.0")
            print("=" * 60)
            print(f"✅ Сервер запущено на {self.host}:{self.port}")
            print(f"\n📡 IP-адреси для підключення:")
            print("-" * 60)
            
            # Отримуємо всі IP-адреси
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            print(f"🏠 Локальна (цей комп'ютер):  {local_ip}:{self.port}")
            
            # Отримуємо всі IP адреси мережі
            try:
                import netifaces
                for interface in netifaces.interfaces():
                    addrs = netifaces.ifaddresses(interface)
                    if netifaces.AF_INET in addrs:
                        for addr in addrs[netifaces.AF_INET]:
                            ip = addr['addr']
                            if not ip.startswith('127.'):
                                print(f"🌐 Мережева: {ip}:{self.port}")
            except:
                # Якщо netifaces не встановлено, показуємо основні
                print(f"🌐 Ваша IP в мережі: {local_ip}:{self.port}")
                print(f"💡 Для інших комп'ютерів використовуйте IP: {local_ip}")
            
            print("-" * 60)
            print("\n🎮 Очікування підключень...")
            print("💡 Натисніть Ctrl+C для зупинки сервера\n")
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    print(f"🔗 Нове підключення з {address[0]}:{address[1]}")
                    
                    client_thread = threading.Thread(target=self.handle_client, 
                                                    args=(client_socket, address))
                    client_thread.daemon = True
                    client_thread.start()
                except:
                    break
                    
        except Exception as e:
            print(f"❌ Помилка запуску сервера: {e}")
        finally:
            self.stop()
    
    def handle_client(self, client_socket, address):
        self.clients.append(client_socket)
        buffer = ""
        
        try:
            while self.running:
                chunk = client_socket.recv(4096)
                if not chunk:
                    break
                    
                buffer += chunk.decode('utf-8', errors='ignore')
                
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line.strip():
                        self.process_message(line.strip(), client_socket)
                        
        except Exception as e:
            print(f"❌ Помилка з клієнтом {address}: {e}")
        finally:
            # Видаляємо клієнта
            if client_socket in self.clients:
                self.clients.remove(client_socket)
            
            # Знаходимо ім'я користувача
            username = self.usernames.get(client_socket, "Невідомий")
            if client_socket in self.usernames:
                del self.usernames[client_socket]
                
            print(f"👋 Клієнт {username} ({address[0]}:{address[1]}) відключився")
            
            # Повідомляємо всіх про вихід
            if username != "Невідомий":
                self.broadcast(f"TEXT@SYSTEM@🔴 {username} покинув(ла) чат!", client_socket)
            
            client_socket.close()
    
    def process_message(self, message, sender_socket):
        parts = message.split('@', 3)
        
        if len(parts) < 1:
            return
            
        msg_type = parts[0]
        
        if msg_type == "TEXT":
            if len(parts) >= 3:
                username = parts[1]
                text = parts[2]
                self.usernames[sender_socket] = username
                
                # Відправляємо всім крім відправника
                self.broadcast(message, sender_socket)
                
                # Логуємо повідомлення
                print(f"💬 {username}: {text}")
                
        elif msg_type == "IMAGE":
            if len(parts) >= 4:
                username = parts[1]
                filename = parts[2]
                self.usernames[sender_socket] = username
                
                # Відправляємо всім крім відправника
                self.broadcast(message, sender_socket)
                
                # Логуємо
                print(f"🖼️ {username} надіслав(ла) зображення: {filename}")
    
    def broadcast(self, message, sender_socket):
        """Надсилає повідомлення всім клієнтам, крім відправника"""
        message_with_newline = message + '\n'
        
        for client in self.clients[:]:  
            if client != sender_socket:
                try:
                    client.send(message_with_newline.encode('utf-8'))
                except:
  
                    if client in self.clients:
                        self.clients.remove(client)
    
    def stop(self):
        self.running = False
        print("\n🛑 Зупинка сервера...")
        

        for client in self.clients:
            try:
                client.close()
            except:
                pass
        
        self.server_socket.close()
        print("✅ Сервер зупинено")

if __name__ == "__main__":
    port_input = input("Введіть порт (Enter для 8080): ").strip()
    port = int(port_input) if port_input else 8080
    
    server = ChatServer(port=port)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n\n⚠️ Отримано сигнал завершення")
        server.stop()