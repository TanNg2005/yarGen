import tkinter as tk
from tkinter import filedialog, messagebox
from core.state import AppState
from core.sample_analyzer import SampleAnalyzer
from core.analyst_report import AnalystReportGenerator

class AnalyzeScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self.analyzer = SampleAnalyzer()
        self.report_gen = AnalystReportGenerator()
        
        self._build_ui()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="PHÂN TÍCH TĨNH MẪU MÃ ĐỘC ĐƠN LẺ", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        select_frame = tk.LabelFrame(self, text=" Chọn mẫu phân tích ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        select_frame.pack(fill="x", padx=20, pady=10)

        self.file_path_var = tk.StringVar()
        entry_path = tk.Entry(select_frame, textvariable=self.file_path_var, font=("Helvetica", 10), bd=1, relief="solid")
        entry_path.pack(side="left", fill="x", expand=True, padx=10, pady=10)

        # Đổi px thành padx
        btn_browse = tk.Button(select_frame, text="Browse...", font=("Helvetica", 9), bg="#34495E", fg="#FFFFFF", bd=0, padx=10, cursor="hand2", command=self._browse_file)
        btn_browse.pack(side="left", padx=5, pady=10)

        # Đổi px thành padx
        btn_analyze = tk.Button(select_frame, text="Chạy Phân Tích", font=("Helvetica", 9, "bold"), bg="#1ABC9C", fg="#FFFFFF", bd=0, padx=15, cursor="hand2", command=self._run_analysis)
        btn_analyze.pack(side="left", padx=5, pady=10)

        res_frame = tk.LabelFrame(self, text=" Kết quả phân tích tĩnh sơ bộ ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        res_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.result_text = tk.Text(res_frame, font=("Consolas", 10), bg="#FFFFFF", fg="#2C3E50", bd=1, relief="solid", wrap="word")
        self.result_text.pack(fill="both", expand=True, padx=10, pady=10)

        action_frame = tk.Frame(self, bg="#ECF0F1")
        action_frame.pack(fill="x", padx=20, pady=10)

        # Đổi px thành padx
        self.btn_export = tk.Button(action_frame, text="Xuất Báo Cáo (.md)", font=("Helvetica", 10, "bold"), bg="#2980B9", fg="#FFFFFF", bd=0, pady=6, padx=20, state="disabled", cursor="hand2", command=self._export_report)
        self.btn_export.pack(side="right")

        self.last_analysis_result = None

    def _browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Chọn mẫu mã độc cần phân tích tĩnh",
            filetypes=[("All Files", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            self.state.selected_single_sample = file_path

    def _run_analysis(self):
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn đường dẫn đến file mẫu trước!")
            return

        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, "[*] Đang tiến hành phân tích tĩnh cấu trúc tệp nhị phân, vui lòng đợi...\n")
        self.update_idletasks()

        res = self.analyzer.analyze_sample(file_path)
        if "error" in res:
            messagebox.showerror("Lỗi", res["error"])
            return

        self.last_analysis_result = res
        self.btn_export.config(state="normal")

        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, f"=== THÔNG TIN TỆP TIN ===\n")
        self.result_text.insert(tk.END, f"Tên file: {res['file_name']}\n")
        self.result_text.insert(tk.END, f"Kích thước: {res['file_size']} Bytes\n")
        self.result_text.insert(tk.END, f"MD5: {res['hashes']['md5']}\n")
        self.result_text.insert(tk.END, f"SHA256: {res['hashes']['sha256']}\n")
        self.result_text.insert(tk.END, f"Tổng số chuỗi (Strings) trích xuất: {res['strings_count']}\n\n")

        pe = res["pe_details"]
        self.result_text.insert(tk.END, f"=== ĐỊNH DẠNG CẤU TRÚC PE ===\n")
        if pe["is_pe"]:
            self.result_text.insert(tk.END, "Kiểu định dạng: Windows Portable Executable (PE)\n")
            self.result_text.insert(tk.END, f"Danh sách các phân vùng ({len(pe['sections'])} sections):\n")
            for sec in pe["sections"]:
                self.result_text.insert(tk.END, f"  - {sec['name']} (VirtualSize: {sec['virtual_size']}, RawSize: {sec['raw_size']})\n")
            
            self.result_text.insert(tk.END, f"\nDanh sách các DLL liên kết hệ thống:\n")
            for dll, funcs in pe["imports"].items():
                self.result_text.insert(tk.END, f"  + {dll} ({len(funcs)} functions imported)\n")
        else:
            self.result_text.insert(tk.END, "Kiểu định dạng: Không phải file thực thi PE chuẩn của Windows.\n")

    def _export_report(self):
        if not self.last_analysis_result:
            return
        
        report_path = self.report_gen.generate_single_report(self.last_analysis_result, self.state.reports_dir)
        if report_path:
            messagebox.showinfo("Thành công", f"Báo cáo phân tích tĩnh đã được xuất ra:\n{report_path}")
        else:
            messagebox.showerror("Lỗi", "Không thể xuất file báo cáo.")