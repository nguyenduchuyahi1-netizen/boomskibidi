import tkinter as tk
from tkinter import messagebox
import random

class TaiXiuPremium:
    def __init__(self, root):
        self.root = root
        self.root.title("Casino Tài Xỉu - Bản Nặn Chống Lộ")
        self.root.geometry("700x950")
        self.root.configure(bg="#051a0d")

        self.so_du = 10000
        self.so_du_hien_thi = 10000
        self.cuoc_tai = 0
        self.cuoc_xiu = 0
        self.chip_dang_chon = 10 
        self.ket_qua = [1, 1, 1]
        self.is_shaken = False

        # --- Header ---
        self.lbl_money = tk.Label(root, text=f"VỐN: {self.so_du_hien_thi}$", font=("Impact", 40), bg="#051a0d", fg="#ffd700")
        self.lbl_money.pack(pady=10)

        # --- Bàn Cược ---
        self.canvas = tk.Canvas(root, width=650, height=450, bg="#0a2e17", highlightthickness=0)
        self.canvas.pack()
        self.draw_table()

        # --- Hệ thống Chọn Chip ---
        tk.Label(root, text="CHỌN MỆNH GIÁ CHIP:", fg="white", bg="#051a0d", font=("Arial", 10, "bold")).pack()
        self.frame_chips = tk.Frame(root, bg="#051a0d")
        self.frame_chips.pack(pady=10)

        self.chip_vals = [10, 50, 100, 500, 1000]
        self.chip_colors = ["#ffffff", "#3498db", "#e91e63", "#f1c40f", "#9b59b6"]
        self.chip_btns = []

        for i, val in enumerate(self.chip_vals):
            btn = tk.Button(self.frame_chips, text=f"{val}$", 
                            command=lambda v=val, idx=i: self.select_chip(v, idx),
                            font=("Arial", 10, "bold"), bg=self.chip_colors[i], 
                            width=6, height=2, relief="flat", cursor="hand2")
            btn.grid(row=0, column=i, padx=5)
            self.chip_btns.append(btn)
        
        self.update_chip_ui(0)

        # --- Nút Điều Khiển ---
        self.btn_frame = tk.Frame(root, bg="#051a0d")
        self.btn_frame.pack(pady=10)

        self.btn_lac = tk.Button(self.btn_frame, text="🎲 LẮC ĐĨA 🎲", command=self.action_lac, font=("Arial", 20, "bold"), 
                                bg="#ffd700", fg="black", width=12, cursor="hand2")
        self.btn_lac.grid(row=0, column=0, padx=10)

        self.btn_huy = tk.Button(self.btn_frame, text="XÓA CƯỢC", command=self.huy_cuoc, font=("Arial", 15, "bold"), 
                                 bg="#c0392b", fg="white", width=10, cursor="hand2")
        self.btn_huy.grid(row=0, column=1, padx=10)

    def select_chip(self, val, idx):
        self.chip_dang_chon = val
        self.update_chip_ui(idx)

    def update_chip_ui(self, selected_idx):
        for i, btn in enumerate(self.chip_btns):
            if i == selected_idx:
                btn.config(bg="#ffd700", fg="black", relief="sunken", bd=4)
            else:
                btn.config(bg=self.chip_colors[i], fg="black", relief="flat", bd=1)

    def draw_table(self):
        # Vùng đặt cược
        self.canvas.create_rectangle(20, 50, 180, 400, fill="#3d0a0a", outline="#ff4444", width=3, tags="bet_tai")
        self.canvas.create_text(100, 100, text="TÀI", fill="#ff4444", font=("Impact", 30), tags="bet_tai")
        self.txt_cuoc_tai = self.canvas.create_text(100, 350, text="0$", fill="white", font=("Arial", 15, "bold"), tags="bet_tai")

        self.canvas.create_rectangle(470, 50, 630, 400, fill="#0a1a3d", outline="#4444ff", width=3, tags="bet_xiu")
        self.canvas.create_text(550, 100, text="XỈU", fill="#4444ff", font=("Impact", 30), tags="bet_xiu")
        self.txt_cuoc_xiu = self.canvas.create_text(550, 350, text="0$", fill="white", font=("Arial", 15, "bold"), tags="bet_xiu")

        # --- ĐĨA PHÓNG TO ---
        # Tọa độ tâm đĩa là (325, 225)
        self.canvas.create_oval(185, 85, 465, 365, fill="#051a0d", outline="", tags="dia_he_thong") # Bóng đổ
        self.dia_id = self.canvas.create_oval(180, 80, 470, 370, fill="#fdfdfd", outline="#b8860b", width=8, tags="dia_he_thong")
        self.canvas.create_oval(210, 110, 440, 340, outline="#1a237e", width=2, tags="dia_he_thong") # Họa tiết trong
        
        # --- BÁT PHÓNG TO (Đảm bảo che hết xúc xắc) ---
        self.bat_id = self.canvas.create_oval(205, 105, 445, 345, fill="#4e2a08", outline="#2b1704", width=6, tags="bat_obj")
        self.txt_guide = self.canvas.create_text(325, 225, text="ĐẶT CỬA", fill="#ffd700", font=("Arial", 12, "bold"), tags="bat_obj")

        self.canvas.tag_bind("bet_tai", "<Button-1>", lambda e: self.place_bet("T"))
        self.canvas.tag_bind("bet_xiu", "<Button-1>", lambda e: self.place_bet("X"))
        self.canvas.tag_bind("bat_obj", "<B1-Motion>", self.on_drag)

    def place_bet(self, loai):
        if self.is_shaken: return 
        if self.so_du < self.chip_dang_chon: return
        if loai == "T" and self.cuoc_xiu > 0: return
        if loai == "X" and self.cuoc_tai > 0: return
        
        if loai == "T":
            self.cuoc_tai += self.chip_dang_chon
            self.canvas.itemconfig(self.txt_cuoc_tai, text=f"{self.cuoc_tai}$")
        else:
            self.cuoc_xiu += self.chip_dang_chon
            self.canvas.itemconfig(self.txt_cuoc_xiu, text=f"{self.cuoc_xiu}$")
        
        self.so_du -= self.chip_dang_chon
        self.animate_money()

    def huy_cuoc(self):
        if self.is_shaken: return
        self.so_du += (self.cuoc_tai + self.cuoc_xiu)
        self.cuoc_tai = 0
        self.cuoc_xiu = 0
        self.canvas.itemconfig(self.txt_cuoc_tai, text="0$")
        self.canvas.itemconfig(self.txt_cuoc_xiu, text="0$")
        self.animate_money()

    def draw_dice_3d(self, x, y, val):
        self.canvas.create_rectangle(x-22, y-22, x+28, y+28, fill="#041a0d", outline="", tags="dice")
        self.canvas.create_rectangle(x-25, y-25, x+25, y+25, fill="#e0e0e0", outline="#999", width=2, tags="dice")
        dots = {1: [(0,0)], 2: [(-12,-12), (12,12)], 3: [(-14,-14), (0,0), (14,14)],
                4: [(-12,-12), (12,-12), (-12,12), (12,12)], 5: [(-12,-12), (12,-12), (0,0), (-12,12), (12,12)],
                6: [(-12,-14), (12,-14), (-12,0), (12,0), (-12,14), (12,14)]}
        c = "#c0392b" if val in [1, 4] else "#2c3e50"
        for dx, dy in dots[val]:
            self.canvas.create_oval(x+dx-5, y+dy-5, x+dx+5, y+dy+5, fill=c, outline=c, tags="dice")

    def action_lac(self):
        if self.cuoc_tai == 0 and self.cuoc_xiu == 0: return
        self.btn_lac.config(state="disabled")
        self.btn_huy.config(state="disabled")
        self.canvas.delete("dice")
        self.canvas.itemconfig("dia_he_thong", state="normal")
        self.canvas.itemconfig("bat_obj", state="normal")
        self.canvas.coords("bat_obj", 205, 105, 445, 345) # Reset bát về trung tâm
        self.canvas.coords(self.txt_guide, 325, 225)
        self.canvas.itemconfig(self.txt_guide, text="ĐANG LẮC...")
        self.shake_animation(0)

    def shake_animation(self, count):
        if count < 15:
            dx, dy = random.randint(-10, 10), random.randint(-10, 10)
            self.canvas.move("dia_he_thong", dx, dy)
            self.canvas.move("bat_obj", dx, dy)
            self.root.after(30, lambda: self.reset_shake(dx, dy, count))
        else: self.finish_shake()

    def reset_shake(self, dx, dy, count):
        self.canvas.move("dia_he_thong", -dx, -dy)
        self.canvas.move("bat_obj", -dx, -dy)
        self.shake_animation(count + 1)

    def finish_shake(self):
        self.ket_qua = [random.randint(1, 6) for _ in range(3)]
        # Tọa độ xúc xắc tập trung ở tâm hơn để không bị lộ mép bát
        pos = [(300, 205), (355, 205), (325, 260)]
        for i in range(3):
            self.draw_dice_3d(pos[i][0], pos[i][1], self.ket_qua[i])
        self.canvas.tag_raise("bat_obj")
        self.canvas.itemconfig(self.txt_guide, text="NẶN ĐI!")
        self.is_shaken = True

    def on_drag(self, event):
        if not self.is_shaken: return
        # Tính toán để bát đi theo chuột (offsets dựa trên bán kính bát mới)
        self.canvas.coords(self.bat_id, event.x-120, event.y-120, event.x+120, event.y+120)
        self.canvas.coords(self.txt_guide, event.x, event.y)
        
        # Ngưỡng nặn để biến mất bát (thoát khỏi vùng đĩa)
        if event.x > 450 or event.y > 380 or event.x < 200 or event.y < 100:
            self.canvas.itemconfig("bat_obj", state="hidden")
            self.canvas.itemconfig("dia_he_thong", state="hidden")
            self.check_win()

    def check_win(self):
        self.is_shaken = False
        tong = sum(self.ket_qua)
        loai = "T" if 11 <= tong <= 17 else "X"
        is_bo_ba = (self.ket_qua[0] == self.ket_qua[1] == self.ket_qua[2])

        lai = 0
        if not is_bo_ba:
            if loai == "T" and self.cuoc_tai > 0: lai = int(self.cuoc_tai * 1.95)
            if loai == "X" and self.cuoc_xiu > 0: lai = int(self.cuoc_xiu * 1.95)
        
        self.so_du += lai
        if lai > 0: self.show_fly_money(lai)
        
        self.cuoc_tai = 0
        self.cuoc_xiu = 0
        self.canvas.itemconfig(self.txt_cuoc_tai, text="0$")
        self.canvas.itemconfig(self.txt_cuoc_xiu, text="0$")

        self.animate_money()
        self.btn_lac.config(state="normal")
        self.btn_huy.config(state="normal")

    def show_fly_money(self, val):
        t = self.canvas.create_text(325, 225, text=f"+{val}$", fill="#2ecc71", font=("Impact", 45))
        def fly(step):
            if step < 30:
                self.canvas.move(t, 0, -3)
                self.root.after(15, lambda: fly(step+1))
            else: self.canvas.delete(t)
        fly(0)

    def animate_money(self):
        if self.so_du_hien_thi != self.so_du:
            step = max(1, abs(self.so_du - self.so_du_hien_thi) // 10)
            if self.so_du_hien_thi < self.so_du: self.so_du_hien_thi += step
            else: self.so_du_hien_thi -= step
            self.lbl_money.config(text=f"VỐN: {self.so_du_hien_thi}$")
            self.root.after(20, self.animate_money)

    if _name_ == "_main_":
        root = tk.Tk()
        app = TaiXiuPremium(root)
        root.mainloop()