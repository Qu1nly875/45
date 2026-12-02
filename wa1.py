from customtkinter import *
from socket import *
import threading
from PIL import Image

set_default_color_theme("green")


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')
        self.minsize(300, 200)
        self.title("Остапленд")
        self.attributes("-alpha", 1.0)
        self.label = None
        self.entry = None
        self.nickname = "qu1nly"
        self.sock = None


        self.is_show_menu = False
        self.menu_width = 30        
        self.menu_min = 30
        self.menu_max = 200
        self.speed_animate_menu = 5
        self.anim_id = None

        self.menu_frame = CTkFrame(self, width=self.menu_width, corner_radius=0)
        self.menu_frame.pack(side='left', fill='y')
        self.menu_frame.pack_propagate(False)

        self.btn = CTkButton(self.menu_frame, text='▶', width=30,
                             command=self.toggle_show_menu)
        self.btn.pack(anchor='nw')

        self.main_area = CTkFrame(self, fg_color='transparent')
        self.main_area.pack(side='right', fill='both', expand=True)

        self.bottom_bar = CTkFrame(self.main_area, fg_color='transparent')
        self.bottom_bar.pack(side='bottom', fill='x', padx=5, pady=5)

        self.send_button = CTkButton(self.bottom_bar, text='>', width=50, height=40, command=self.send_message,)
        self.send_button.pack(side='right', padx=(5, 0))

        self.message_entry = CTkEntry(self.bottom_bar,
                                      placeholder_text='Введіть повідомлення:',
                                      height=40,corner_radius=20,border_color="green")
        self.message_entry.pack(side='left', fill='x', expand=True)
        # додала enter
        self.message_entry.bind('', lambda event: self.send_message())

        self.chat_field = CTkScrollableFrame(self.main_area, fg_color="grey")
        self.chat_field.pack(side='top', fill='both', expand=True, padx=5, pady=(5, 0))

        # додала виклик підключення
        self.connect_to_server()

    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.btn.configure(text='▶')
            if self.label:
                self.label.destroy()
                self.label = None
            if self.entry:
                self.entry.destroy()
                self.entry = None
        else:
            self.is_show_menu = True
            self.btn.configure(text='◀')
            self.label = CTkLabel(self.menu_frame, text='Імʼя')
            self.label.pack(pady=(30, 5))
            self.entry = CTkEntry(self.menu_frame)
            self.entry.pack(padx=5)

        if self.anim_id:
            self.after_cancel(self.anim_id)
        self.show_menu()

    def show_menu(self):
        target = self.menu_max if self.is_show_menu else self.menu_min

        if self.menu_width < target:
            self.menu_width = min(self.menu_width + self.speed_animate_menu, target)
        elif self.menu_width > target:
            self.menu_width = max(self.menu_width - self.speed_animate_menu, target)

        self.menu_frame.configure(width=self.menu_width)

        if self.menu_width != target:
            self.anim_id = self.after(10, self.show_menu)
        else:
            self.anim_id = None

    def add_message(self,message,img=None, mine=False):
        color = "green" if mine else "yellow"
        side = 'e' if mine else 'w'
        message_frame = CTkFrame(self.chat_field,fg_color=color,corner_radius=30,)
        message_frame.pack(pady=5,anchor=side)
        # self.winfo_width
        wraplenght_size = max(self.winfo_width()-self.menu_width-60,100)
        if img:
            pass
        else:
            # wraplength, дужка перед .pack, text_color
            CTkLabel(message_frame,text=message,text_color="white" if mine else "black",wraplength=wraplenght_size,
            justify="left").pack(padx=10,pady=5)

    def connect_to_server(self):
        try:
            self.sock = socket(AF_INET,SOCK_STREAM)
            self.sock.settimeout(3)
            self.sock.connect(('localhost',8080))
            self.sock.settimeout(None)
            self.sock.send(self.nickname.encode())
            # daemon=True
            threading.Thread(target=self.recv_message, daemon=True).start()
        except:
            self.sock = None
            self.add_message('Немає підключення до серверу')


    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                # вирівняла відступи
                if not chunk:
                    break
                buffer += chunk.decode()
                # додала розбір рядків
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:
                break
        if self.sock:
            self.sock.close()
            self.sock = None

    # дописала handle_line
    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 2)
        if parts[0] == "TEXT" and len(parts) == 3:
            sender, text = parts[1], parts[2]
            if sender == self.nickname:
                return
            self.after(0, lambda: self.add_message(f"{sender}: {text}"))

    def send_message(self):
        message = self.message_entry.get()
        if not message:
            return
        if not self.sock:
            self.add_message('Немає підключення до сервера')
            # додала return
            return
        try:
            # \n, формат TEXT@
            data = f"TEXT@{self.nickname}@{message}\n"
            self.sock.sendall(data.encode())
            self.add_message(f"{self.nickname}: {message}", mine=True)
            # message_entry, delete
            self.message_entry.delete(0,END)
        except:
            self.add_message('Не вдалося надіслати повідомлення')
win = MainWindow()
win.mainloop()
