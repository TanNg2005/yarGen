import os
import tkinter as tk
from tkinter import filedialog, messagebox
from core.state import AppState
from core.yara_engine import YaraEngine

class ValidateScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self.engine = YaraEngine()
        
        self._build_ui()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="KIỂM THỬ VÀ XÁC MINH CHẤT LƯỢNG LUẬT YARA", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        rule_frame = tk.LabelFrame(self, text=" Cấu hình luật YARA mục tiêu ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        rule_frame.pack(fill="x", padx=20, pady=10)

        self.rule_path_var = tk.StringVar()
        entry_rule = tk.Entry(rule_frame, textvariable=self.rule_path_var, font=("Helvetica", 10), bd=1, relief="solid")
        entry_rule.pack(side="left", fill="x", expand=True, padx=10, pady=10)

        # Đổi px thành padx
        btn_browse_rule = tk.Button(rule_frame, text="Browse Rule...", font=("Helvetica", 9), bg="#34495E", fg="#FFFFFF", bd=0, padx=10, cursor="hand2", command=self._browse_rule)
        btn_browse_rule.pack(side="left", padx=5, pady=10)

        # Đổi px thành padx
        btn_compile = tk.Button(rule_frame, text="Kiểm Tra Biên Dịch", font=("Helvetica", 9, "bold"), bg="#2980B9", fg="#FFFFFF", bd=0, padx=15, cursor="hand2", command=self._check_compile)
        btn_compile.pack(side="left", padx=5, pady=10)

        scan_frame = tk.LabelFrame(self, text=" Cấu hình đối tượng rà quét thử nghiệm ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        scan_frame.pack(fill="x", padx=20, pady=10)

        self.target_path_var = tk.StringVar()
        entry_target = tk.Entry(scan_frame, textvariable=self.target_path_var, font=("Helvetica", 10), bd=1, relief="solid")
        entry_target.pack(side="left", fill="x", expand=True, padx=10, pady=10)

        # Đổi px thành padx
        btn_browse_target = tk.Button(scan_frame, text="Browse Target...", font=("Helvetica", 9), bg="#34495E", fg="#FFFFFF", bd=0, padx=10, cursor="hand2", command=self._browse_target)
        btn_browse_target.pack(side="left", padx=5, pady=10)

        # Đổi px thành padx
        btn_scan = tk.Button(scan_frame, text="Khởi Chạy Quét Thử", font=("Helvetica", 9, "bold"), bg="#1ABC9C", fg="#FFFFFF", bd=0, padx=15, cursor="hand2", command=self._run_scan)
        btn_scan.pack(side="left", padx=5, pady=10)

        res_frame = tk.LabelFrame(self, text=" Kết quả thực thi quét rà soát (Scan Output Console) ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        res_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.console_text = tk.Text(res_frame, font=("Consolas", 10), bg="#FFFFFF", fg="#2C3E50", bd=1, relief="solid", wrap="word")
        self.console_text.pack(fill="both", expand=True, padx=10, pady=10)

    def _browse_rule(self):
        rule_file = filedialog.askopenfilename(
            title="Chọn tệp tin luật YARA (.yar) cần kiểm thử",
            initialdir=self.state.rules_dir,
            filetypes=[("YARA Rules", "*.yar"), ("All Files", "*.*")]
        )
        if rule_file:
            self.rule_path_var.set(rule_file)

    def _browse_target(self):
        target = filedialog.askdirectory(title="Chọn thư mục chứa tệp tin mục tiêu rà quét")
        if not target:
            target = filedialog.askopenfilename(title="Chọn tệp tin mục tiêu rà quét")
        if target:
            self.target_path_var.set(target)

    def _check_compile(self):
        rule_path = self.rule_path_var.get().strip()
        if not rule_path or not os.path.exists(rule_path):
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn đường dẫn file luật YARA hợp lệ.")
            return

        with open(rule_path, "r", encoding="utf-8", errors="replace") as f:
            rule_text = f.read()

        self.console_text.delete("1.0", tk.END)
        self.console_text.insert(tk.END, f"[*] Đang nạp luật từ: {rule_path}\n")
        self.console_text.insert(tk.END, f"[*] Đang thực thi biên dịch thử nghiệm với cấu hình backend: '{self.state.current_yara_backend}'...\n")
        self.update_idletasks()

        res = self.engine.compile_rule_text(rule_text)
        if res["success"]:
            self.console_text.insert(tk.END, f"[SUCCESS] Biên dịch hoàn tất thành công! Không phát hiện lỗi cú pháp.\n")
            self.console_text.insert(tk.END, f"Backend đã dùng: {res['backend_used']}\n")
            messagebox.showinfo("Thành công", "Luật YARA chuẩn cú pháp, sẵn sàng quét mục tiêu!")
        else:
            self.console_text.insert(tk.END, f"[FAILED] Phát hiện lỗi cú pháp cấu trúc luật:\n")
            self.console_text.insert(tk.END, f"----------------------------------------\n")
            self.console_text.insert(tk.END, f"{res['error']}\n")
            messagebox.showerror("Lỗi cú pháp", "Biên dịch thất bại. Vui lòng kiểm tra lại cấu trúc chuỗi luật.")

    def _run_scan(self):
        rule_path = self.rule_path_var.get().strip()
        target_path = self.target_path_var.get().strip()

        if not rule_path or not os.path.exists(rule_path):
            messagebox.showwarning("Cảnh báo", "Vui lòng cấu hình file luật YARA trước khi quét.")
            return
        if not target_path or not os.path.exists(target_path):
            messagebox.showwarning("Cảnh báo", "Vui lòng cấu hình đường dẫn đối tượng đích cần rà quét.")
            return

        self.console_text.delete("1.0", tk.END)
        self.console_text.insert(tk.END, f"[*] Bắt đầu tiến trình quét mục tiêu: {target_path}\n")
        self.console_text.insert(tk.END, f"[*] Tiến trình chạy ngầm cục bộ, vui lòng đợi...\n")
        self.update_idletasks()

        matches = self.engine.scan_target(rule_path, target_path)
        
        self.console_text.insert(tk.END, f"[*] Quá trình quét hoàn tất!\n")
        self.console_text.insert(tk.END, f"========================================\n")
        self.console_text.insert(tk.END, f"TỔNG SỐ ĐỐI TƯỢNG PHÁT HIỆN: {len(matches)}\n")
        self.console_text.insert(tk.END, f"========================================\n\n")

        if not matches:
            self.console_text.insert(tk.END, "[INFO] Sạch! Không có tệp tin nào khớp với luật YARA mục tiêu.\n")
        else:
            for m in matches:
                self.console_text.insert(tk.END, f"[ALERT] Phát hiện mục tiêu nghi nhiễm độc:\n")
                self.console_text.insert(tk.END, f"  - File: {m['file']}\n")
                self.console_text.insert(tk.END, f"  - Luật kích hoạt: {', '.join(m['rules'])}\n")
                self.console_text.insert(tk.END, f"----------------------------------------\n")