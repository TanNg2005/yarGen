import os
import tkinter as tk
from tkinter import messagebox
from core.state import AppState

class ReportsScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#ECF0F1")
        self.state = AppState()
        self._build_ui()
        self._refresh_reports_list()

    def _build_ui(self):
        title_lbl = tk.Label(
            self, 
            text="QUẢN LÝ VÀ ĐỌC BÁO CÁO PHÂN TÍCH", 
            font=("Helvetica", 14, "bold"), 
            bg="#ECF0F1", fg="#2C3E50"
        )
        title_lbl.pack(anchor="w", padx=20, pady=15)

        paned_window = tk.PanedWindow(self, orient="horizontal", bg="#BDC3C7")
        paned_window.pack(fill="both", expand=True, padx=20, pady=10)

        left_frame = tk.Frame(paned_window, bg="#ECF0F1")
        
        btn_refresh = tk.Button(left_frame, text="Tải lại danh sách", font=("Helvetica", 9), bg="#34495E", fg="#FFFFFF", bd=0, pady=4, cursor="hand2", command=self._refresh_reports_list)
        btn_refresh.pack(fill="x", pady=(0, 5))

        self.files_listbox = tk.Listbox(left_frame, font=("Helvetica", 9), bd=1, relief="solid")
        self.files_listbox.pack(fill="both", expand=True)
        self.files_listbox.bind("<<ListboxSelect>>", self._on_file_selected)
        
        paned_window.add(left_frame, width=250)

        right_frame = tk.Frame(paned_window, bg="#ECF0F1")
        
        self.viewer_text = tk.Text(right_frame, font=("Consolas", 9), bg="#FFFFFF", fg="#2C3E50", bd=1, relief="solid", wrap="word")
        self.viewer_text.pack(fill="both", expand=True)
        
        paned_window.add(right_frame)

    def _refresh_reports_list(self):
        self.files_listbox.delete(0, tk.END)
        if not os.path.exists(self.state.reports_dir):
            return

        files = [f for f in os.listdir(self.state.reports_dir) if f.endswith(('.md', '.csv'))]
        files.sort(key=lambda x: os.path.getmtime(os.path.join(self.state.reports_dir, x)), reverse=True)

        for f in files:
            self.files_listbox.insert(tk.END, f)

    def _on_file_selected(self, event):
        selection = self.files_listbox.curselection()
        if not selection:
            return

        file_name = self.files_listbox.get(selection[0])
        full_path = os.path.join(self.state.reports_dir, file_name)

        self.viewer_text.delete("1.0", tk.END)
        
        try:
            with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            self.viewer_text.insert(tk.END, content)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đọc file báo cáo: {str(e)}")