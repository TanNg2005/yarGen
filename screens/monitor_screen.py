import tkinter as tk
from tkinter import messagebox
from core.state import AppState
from core.runner import BackgroundRunner

class MonitorScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self.runner = BackgroundRunner()
        
        self._build_ui()
        self._poll_logs()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="HỆ THỐNG GIÁM SÁT TIẾN TRÌNH NGẦM REAL-TIME", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        control_frame = tk.Frame(self, bg="#ECF0F1")
        control_frame.pack(fill="x", padx=20, pady=5)

        # Đổi px thành padx
        btn_clear = tk.Button(control_frame, text="Xóa Cửa Sổ Log", font=("Helvetica", 9), bg="#7F8C8D", fg="#FFFFFF", bd=0, padx=12, pady=5, cursor="hand2", command=self._clear_monitor_view)
        btn_clear.pack(side="left", padx=5)

        # Đổi px thành padx
        btn_stop = tk.Button(control_frame, text="Cưỡng Bức Dừng Tác Vụ (Abort)", font=("Helvetica", 9, "bold"), bg="#C0392B", fg="#FFFFFF", bd=0, padx=15, pady=5, cursor="hand2", command=self._abort_task)
        btn_stop.pack(side="right", padx=5)

        console_frame = tk.LabelFrame(self, text=" Dòng chảy dữ liệu đầu ra tiêu chuẩn (Standard Output Log) ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        console_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.log_text = tk.Text(console_frame, font=("Consolas", 9), bg="#1E1E1E", fg="#F8F8F2", insertbackground="white", bd=0, wrap="word")
        self.log_text.pack(side="left", fill="both", expand=True, padx=(5,0), pady=5)

        scrollbar = tk.Scrollbar(console_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0,5), pady=5)

        self.last_log_count = 0

    def _clear_monitor_view(self):
        self.state.clear_log()
        self.log_text.delete("1.0", tk.END)
        self.last_log_count = 0

    def _abort_task(self):
        if self.runner.is_running():
            if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn hủy cưỡng bức tiến trình đang chạy ngầm không?"):
                self.runner.terminate_current_task()
        else:
            messagebox.showinfo("Thông báo", "Hiện tại không có tác vụ nào đang chạy.")

    def _poll_logs(self):
        current_logs = self.state.get_logs()
        current_count = len(current_logs)

        if current_count > self.last_log_count:
            new_lines = current_logs[self.last_log_count:]
            self.log_text.configure(state="normal")
            for line in new_lines:
                self.log_text.insert(tk.END, line + "\n")
            self.log_text.see(tk.END)
            self.last_log_count = current_count

        self.after(500, self._poll_logs)