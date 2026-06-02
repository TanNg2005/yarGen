import tkinter as tk
from tkinter import messagebox
from core.state import AppState

class WebModeScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self._build_ui()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="CẤU HÌNH VÀ KÍCH HOẠT LOCAL WEB MODE", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        status_frame = tk.LabelFrame(self, text=" Trạng thái Local Web Server ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        status_frame.pack(fill="x", padx=20, pady=10)

        self.status_var = tk.StringVar(value="ĐANG TẮT (Offline)")
        lbl_status_title = tk.Label(status_frame, text="Trạng thái hệ thống:", font=("Helvetica", 10), bg="#ECF0F1")
        lbl_status_title.grid(row=0, column=0, sticky="w", padx=15, pady=10)

        self.lbl_status_val = tk.Label(status_frame, textvariable=self.status_var, font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#C0392B")
        self.lbl_status_val.grid(row=0, column=1, sticky="w", padx=5, pady=10)

        lbl_url_title = tk.Label(status_frame, text="Địa chỉ truy cập mạng cục bộ:", font=("Helvetica", 10), bg="#ECF0F1")
        lbl_url_title.grid(row=1, column=0, sticky="w", padx=15, pady=10)

        self.url_entry_var = tk.StringVar(value="http://127.0.0.1:8088")
        self.url_entry = tk.Entry(status_frame, textvariable=self.url_entry_var, font=("Consolas", 10), bd=1, relief="solid", state="readonly", width=30)
        self.url_entry.grid(row=1, column=1, sticky="w", padx=5, pady=10)

        btn_toggle = tk.Button(
            self, 
            text="Bật / Tắt Web Server Cục Bộ", 
            font=("Helvetica", 10, "bold"), 
            bg="#16A085", fg="#FFFFFF", bd=0, padx=20, pady=8, cursor="hand2",
            command=self._toggle_web_server
        )
        btn_toggle.pack(anchor="w", padx=20, pady=15)

        tip_frame = tk.LabelFrame(self, text=" Lưu ý kiến thức hội đồng ", font=("Helvetica", 9, "bold"), bg="#ECF0F1", fg="#7F8C8D")
        tip_frame.pack(fill="x", padx=20, pady=10)
        
        tip_lbl = tk.Label(
            tip_frame, 
            text="Giao diện Web sử dụng kiến trúc Flask liên kết phi tập trung, hỗ trợ Server-Sent Events (SSE)\nđể đẩy trực tiếp nhật ký log của yarGen từ tiến trình con nền lên trình duyệt thời gian thực.",
            font=("Helvetica", 9, "italic"), bg="#ECF0F1", fg="#7F8C8D", justify="left", padx=10, pady=5
        )
        tip_lbl.pack(anchor="w")

    def _toggle_web_server(self):
        if not self.state.is_web_mode_running:
            self.state.is_web_mode_running = True
            self.status_var.set("ĐANG CHẠY (Online)")
            self.lbl_status_val.config(fg="#27AE60")
            messagebox.showinfo("Thành công", "Đã kích hoạt cổng chờ Web Server cục bộ!\nBây giờ bạn có thể mở file web_server.py để chạy song song hoặc phân phối API.")
        else:
            self.state.is_web_mode_running = False
            self.status_var.set("ĐANG TẮT (Offline)")
            self.lbl_status_val.config(fg="#C0392B")
            messagebox.showinfo("Thông báo", "Đã ngắt cổng kết nối máy chủ cục bộ.")