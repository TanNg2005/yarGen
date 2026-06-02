import os
import tkinter as tk
from tkinter import messagebox
from core.state import AppState
from core.family_signature import FamilySignatureGenerator
from core.quality_gate import RuleDoctor
from core.family_passport import FamilyPassportGenerator

class AnalysisSuiteScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self.sig_generator = FamilySignatureGenerator()
        self.doctor = RuleDoctor()
        self.passport_gen = FamilyPassportGenerator()
        
        self._build_ui()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="CENTER OF EXCELLENCE: FAMILY DNA LAB SUITE", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        desc_frame = tk.LabelFrame(self, text=" Tính năng Tổng hợp & Chấm điểm chất lượng chuyên sâu ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        desc_frame.pack(fill="x", padx=20, pady=10)

        desc_lbl = tk.Label(
            desc_frame, 
            text="Hệ thống sẽ chạy đồng thời thuật toán bóc tách DNA, phân tích khuyết tật luật thông qua Rule Doctor\nvà xuất bản Hồ sơ căn cước (Malware Family Passport) đầy đủ ra thư mục reports/.",
            font=("Helvetica", 9, "italic"), bg="#ECF0F1", fg="#2C3E50", justify="left", pady=10, padx=10
        )
        desc_lbl.pack(anchor="w")

        # Đổi px thành padx
        btn_run_suite = tk.Button(
            desc_frame, 
            text="Khởi Chạy Toàn Diện Luồng Phân Tích", 
            font=("Helvetica", 10, "bold"), 
            bg="#8E44AD", fg="#FFFFFF", bd=0, padx=20, pady=8, cursor="hand2", 
            command=self._execute_suite_analysis
        )
        btn_run_suite.pack(anchor="w", padx=15, pady=10)

        dash_frame = tk.LabelFrame(self, text=" Bảng điều khiển kết quả giám định chất lượng ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        dash_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.score_var = tk.StringVar(value="-- / 100")
        self.rating_var = tk.StringVar(value="Chưa có dữ liệu phân tích")

        score_lbl_title = tk.Label(dash_frame, text="ĐIỂM CHẤT LƯỢNG LUẬT:", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        score_lbl_title.pack(anchor="w", padx=15, pady=(15, 5))

        self.score_lbl = tk.Label(dash_frame, textvariable=self.score_var, font=("Helvetica", 24, "bold"), bg="#ECF0F1", fg="#D35400")
        self.score_lbl.pack(anchor="w", padx=15)

        self.rating_lbl = tk.Label(dash_frame, textvariable=self.rating_var, font=("Helvetica", 11, "bold"), bg="#ECF0F1", fg="#2C3E50")
        self.rating_lbl.pack(anchor="w", padx=15, pady=(5, 15))

        warning_sub_frame = tk.LabelFrame(dash_frame, text=" Các cảnh báo khuyết tật phát hiện bởi Rule Doctor ", font=("Helvetica", 9, "bold"), bg="#ECF0F1", fg="#C0392B")
        warning_sub_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self.warning_text = tk.Text(warning_sub_frame, font=("Consolas", 9), bg="#FFFFFF", fg="#C0392B", bd=1, relief="solid", wrap="word")
        self.warning_text.pack(fill="both", expand=True, padx=10, pady=10)

    def _execute_suite_analysis(self):
        target_dir = self.state.selected_family_dir
        if not target_dir or not os.path.exists(target_dir):
            messagebox.showwarning("Cảnh báo", "Vui lòng qua màn hình 'Quản lý họ mã độc' để thiết lập thư mục tập mẫu đích trước!")
            return

        self.warning_text.delete("1.0", tk.END)
        self.warning_text.insert(tk.END, "[*] Đang thu thập thông tin cấu trúc vân tay DNA...\n")
        self.update_idletasks()

        family_res = self.sig_generator.process_family_directory(target_dir)
        if "error" in family_res:
            messagebox.showerror("Lỗi", family_res["error"])
            return

        rule_text = self.sig_generator.generate_yara_rule(family_res)
        doctor_res = self.doctor.evaluate_rule(rule_text)

        self.score_var.set(f"{doctor_res['score']} / 100")
        self.rating_var.set(f"Phân cấp: {doctor_res['rating']}")

        self.warning_text.delete("1.0", tk.END)
        if not doctor_res["warnings"]:
            self.warning_text.insert(tk.END, "[✓] Hoàn hảo! Rule Doctor không ghi nhận khuyết tật hay nguy cơ False Positive nào trong cấu trúc luật.\n")
        else:
            for idx, warn in enumerate(doctor_res["warnings"], start=1):
                self.warning_text.insert(tk.END, f" Cảnh báo #{idx}: {warn}\n\n")

        passport_path = self.passport_gen.generate_family_passport(family_res, doctor_res, self.state.reports_dir)
        
        if passport_path:
            messagebox.showinfo(
                "Thành công toàn diện", 
                f"Quá trình phân tích chuyên sâu hoàn tất!\n\nĐã kết xuất trọn bộ Hồ sơ vân tay họ mã độc (.md) cùng các bảng phụ lục đặc trưng (.csv) tại:\n{self.state.reports_dir}"
            )
        else:
            messagebox.showerror("Lỗi hệ thống", "Không thể xuất bản tệp tin hồ sơ tổng hợp.")