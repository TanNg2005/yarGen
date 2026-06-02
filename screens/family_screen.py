import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from core.state import AppState
from core.family_signature import FamilySignatureGenerator

class FamilyScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self.sig_generator = FamilySignatureGenerator()
        
        self._build_ui()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="TRÍCH XUẤT ĐẶC TRƯNG CHUNG HỌ MÃ ĐỘC", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        config_frame = tk.LabelFrame(self, text=" Cấu hình tập mẫu họ mã độc ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        config_frame.pack(fill="x", padx=20, pady=10)

        dir_label = tk.Label(config_frame, text="Thư mục họ mẫu:", font=("Helvetica", 10), bg="#ECF0F1")
        dir_label.grid(row=0, column=0, sticky="w", padx=10, pady=10)

        self.dir_path_var = tk.StringVar()
        entry_dir = tk.Entry(config_frame, textvariable=self.dir_path_var, font=("Helvetica", 10), bd=1, relief="solid", width=50)
        entry_dir.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

        btn_browse = tk.Button(config_frame, text="Browse...", font=("Helvetica", 9), bg="#34495E", fg="#FFFFFF", bd=0, padx=10, cursor="hand2", command=self._browse_directory)
        btn_browse.grid(row=0, column=2, padx=5, pady=10)

        coverage_label = tk.Label(config_frame, text="Tỷ lệ bao phủ (Coverage):", font=("Helvetica", 10), bg="#ECF0F1")
        coverage_label.grid(row=1, column=0, sticky="w", padx=10, pady=10)

        self.coverage_var = tk.DoubleVar(value=0.6)
        slider_coverage = tk.Scale(config_frame, from_=0.1, to=1.0, resolution=0.05, orient="horizontal", variable=self.coverage_var, bg="#ECF0F1", bd=0, highlightthickness=0)
        slider_coverage.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        btn_process = tk.Button(config_frame, text="Tìm Đặc Trưng Chung", font=("Helvetica", 9, "bold"), bg="#1ABC9C", fg="#FFFFFF", bd=0, padx=15, pady=5, cursor="hand2", command=self._process_family)
        btn_process.grid(row=1, column=2, padx=5, pady=5)

        table_frame = tk.LabelFrame(self, text=" Các đặc trưng chung thỏa mãn điều kiện bao phủ ", font=("Helvetica", 10, "bold"), bg="#ECF0F1", fg="#34495E")
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree = ttk.Treeview(table_frame, columns=("No", "String", "Count", "Percentage"), show="headings")
        self.tree.heading("No", text="STT")
        self.tree.heading("String", text="Chuỗi đặc trưng tĩnh trích xuất được")
        self.tree.heading("Count", text="Số mẫu xuất hiện")
        self.tree.heading("Percentage", text="Tỷ lệ phần trăm (%)")

        self.tree.column("No", width=50, anchor="center")
        self.tree.column("String", width=600, anchor="w")
        self.tree.column("Count", width=120, anchor="center")
        self.tree.column("Percentage", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10,0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0,10), pady=10)

    def _browse_directory(self):
        dir_path = filedialog.askdirectory(title="Chọn thư mục chứa tập mẫu của họ mã độc")
        if dir_path:
            self.dir_path_var.set(dir_path)
            self.state.selected_family_dir = dir_path

    def _process_family(self):
        dir_path = self.dir_path_var.get().strip()
        if not dir_path or not os.path.isdir(dir_path):
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một thư mục chứa mẫu hợp lệ trước!")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        coverage_val = self.coverage_var.get()
        res = self.sig_generator.process_family_directory(dir_path, coverage=coverage_val)
        if "error" in res:
            messagebox.showerror("Lỗi", res["error"])
            return

        features = res.get("features", [])
        if not features:
            messagebox.showinfo("Thông báo", f"Không tìm thấy chuỗi đặc trưng tĩnh chung nào đạt ngưỡng bao phủ {coverage_val * 100}% trên tổng số {res['total_samples']} mẫu.")
            return

        for idx, feat in enumerate(features, start=1):
            self.tree.insert("", "end", values=(
                idx, 
                feat["string"], 
                f"{feat['appearance_count']}/{res['total_samples']}", 
                f"{feat['percentage']:.1f}%"
            ))
            
        messagebox.showinfo("Thành công", f"Đã quét {res['total_samples']} mẫu. Tìm thấy {len(features)} chuỗi đặc trưng chung phù hợp!")