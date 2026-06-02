import os
import tkinter as tk
from tkinter import messagebox
from core.state import AppState
from core.family_signature import FamilySignatureGenerator
from core.runner import BackgroundRunner
from core.quality_gate import RuleDoctor

class GenerateScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self.sig_generator = FamilySignatureGenerator()
        self.runner = BackgroundRunner()
        self.doctor = RuleDoctor()
        
        self._build_ui()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="CẤU HÌNH VÀ TỰ ĐỘNG SINH LUẬT YARA", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        quick_frame = tk.LabelFrame(self, text=" Tùy chọn 1: Sinh luật nhanh dựa trên đặc trưng cấu trúc họ mã độc ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        quick_frame.pack(fill="x", padx=20, pady=10)

        lbl_desc1 = tk.Label(quick_frame, text="Hệ thống sẽ lấy các chuỗi chung thỏa mãn coverage từ màn hình trước để đóng gói thành tệp .yar", font=("Helvetica", 9, "italic"), bg="#ECF0F1", fg="#7F8C8D")
        lbl_desc1.pack(anchor="w", padx=10, pady=5)

        # Đổi px thành padx
        btn_quick_gen = tk.Button(quick_frame, text="Sinh và Lưu Luật Nhanh", font=("Helvetica", 9, "bold"), bg="#2980B9", fg="#FFFFFF", bd=0, padx=15, pady=6, cursor="hand2", command=self._run_quick_generation)
        btn_quick_gen.pack(anchor="w", padx=10, pady=10)

        advanced_frame = tk.LabelFrame(self, text=" Tùy chọn 2: Sinh luật nâng cao kết hợp chắt lọc Goodware (yarGen) ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        advanced_frame.pack(fill="x", padx=20, pady=10)

        lbl_desc2 = tk.Label(advanced_frame, text="Sử dụng mã nguồn tích hợp yarGen để quét tập mẫu và đối chiếu cơ sở dữ liệu mẫu sạch trong thư mục dbs/", font=("Helvetica", 9, "italic"), bg="#ECF0F1", fg="#7F8C8D")
        lbl_desc2.pack(anchor="w", padx=10, pady=5)

        param_frame = tk.Frame(advanced_frame, bg="#ECF0F1")
        param_frame.pack(fill="x", padx=10, pady=5)

        self.cb_nosimple_var = tk.BooleanVar(value=True)
        cb_nosimple = tk.Checkbutton(param_frame, text="Bỏ qua luật đơn giản (--nosimple)", variable=self.cb_nosimple_var, bg="#ECF0F1", font=("Helvetica", 9))
        cb_nosimple.pack(side="left", padx=5)

        self.cb_nomagic_var = tk.BooleanVar(value=True)
        cb_nomagic = tk.Checkbutton(param_frame, text="Bỏ qua magic kiểm tra kiểu file (--nomagic)", variable=self.cb_nomagic_var, bg="#ECF0F1", font=("Helvetica", 9))
        cb_nomagic.pack(side="left", padx=15)

        # Đổi px thành padx
        btn_adv_gen = tk.Button(advanced_frame, text="Khởi Chạy Tiến Trình yarGen Ngầm", font=("Helvetica", 9, "bold"), bg="#E67E22", fg="#FFFFFF", bd=0, padx=15, pady=6, cursor="hand2", command=self._run_yargen_generation)
        btn_adv_gen.pack(anchor="w", padx=10, pady=10)

    def _run_quick_generation(self):
        target_dir = self.state.selected_family_dir
        if not target_dir or not os.path.exists(target_dir):
            messagebox.showwarning("Cảnh báo", "Vui lòng qua màn hình 'Quản lý họ mã độc' để chọn thư mục mẫu và chạy trích xuất đặc trưng trước!")
            return

        res = self.sig_generator.process_family_directory(target_dir)
        if "error" in res or not res.get("features"):
            messagebox.showerror("Lỗi", "Không có đủ dữ liệu đặc trưng chung để đóng gói thành luật YARA.")
            return

        rule_text = self.sig_generator.generate_yara_rule(res)
        
        family_name = res["family_name"]
        safe_name = "".join([c if c.isalnum() else "_" for c in family_name])
        output_path = os.path.join(self.state.rules_dir, f"sig_gen_{safe_name}.yar")

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(rule_text)
            messagebox.showinfo("Thành công", f"Luật YARA đã được tạo và lưu thành công tại:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Lỗi hệ thống", f"Không thể lưu file luật: {str(e)}")

    def _run_yargen_generation(self):
        target_dir = self.state.selected_family_dir
        if not target_dir or not os.path.exists(target_dir):
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn thư mục chứa tập mẫu mã độc tại màn hình 'Quản lý họ mã độc' trước!")
            return

        family_name = os.path.basename(target_dir.rstrip(r"\/"))
        safe_name = "".join([c if c.isalnum() else "_" for c in family_name])
        output_rule_path = os.path.join(self.state.rules_dir, f"yargen_{safe_name}.yar")

        cmd = [
            "python", 
            os.path.join(self.state.base_dir, "yarGen.py"),
            "-m", target_dir,
            "--output", output_rule_path
        ]

        if self.cb_nosimple_var.get(): cmd.append("--nosimple")
        if self.cb_nomagic_var.get(): cmd.append("--nomagic")

        status = self.runner.start_task(cmd, cwd=self.state.base_dir)
        if status:
            messagebox.showinfo("Thông báo", "Tiến trình yarGen đã được kích hoạt ẩn thành công dưới nền hệ thống!\nHệ thống sẽ tự động chuyển bạn sang màn hình Monitor để theo dõi dòng chảy log.")
            try:
                self.master.master.show_screen("Monitor")
            except:
                pass
        else:
            messagebox.showerror("Lỗi khởi chạy", "Không thể kích hoạt tiến trình con ngầm. Vui lòng kiểm tra lại cấu hình Python.")