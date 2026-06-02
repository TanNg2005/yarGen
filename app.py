import tkinter as tk
from tkinter import messagebox

# Import tất cả các màn hình giao diện (Chúng ta sẽ viết code các file này ngay sau đây)
from screens.analyze_screen import AnalyzeScreen
from screens.family_screen import FamilyScreen
from screens.generate_screen import GenerateScreen
from screens.monitor_screen import MonitorScreen
from screens.validate_screen import ValidateScreen
from screens.reports_screen import ReportsScreen
from screens.analysis_suite_screen import AnalysisSuiteScreen
from screens.web_mode_screen import WebModeScreen

class MainApplication:
    def __init__(self, root: tk.Tk):
        self.root = root
        
        # Khởi tạo giao diện chính bằng cơ chế Grid
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # 1. Tạo Thanh Điều Hướng Bên Trái (Sidebar Frame)
        self.sidebar_frame = tk.Frame(self.root, bg="#2C3E50", width=220)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_propagate(False) # Giữ cố định độ rộng thanh sidebar

        # 2. Tạo Vùng Hiển Thị Nội Dung Bên Phải (Content Frame)
        self.content_frame = tk.Frame(self.root, bg="#ECF0F1")
        self.content_frame.grid(row=0, column=1, sticky="nsew")

        # Từ điển chứa các màn hình
        self.screens = {}
        self.current_screen = None

        # Khởi tạo thanh menu điều hướng
        self._build_sidebar()
        
        # Khởi tạo các màn hình vào bộ nhớ
        self._init_all_screens()

        # Hiển thị màn hình mặc định đầu tiên (Phân tích mẫu đơn lẻ)
        self.show_screen("Analyze")

    def _build_sidebar(self):
        """Xây dựng tiêu đề và các nút bấm chức năng trên thanh Sidebar"""
        # Tiêu đề Sidebar
        title_label = tk.Label(
            self.sidebar_frame, 
            text="MALWARE YARA\nGENERATOR", 
            fg="#FFFFFF", bg="#2C3E50", 
            font=("Helvetica", 12, "bold"),
            pady=15
        )
        title_label.pack(fill="x")
        
        # Đường kẻ chia cắt
        separator = tk.Frame(self.sidebar_frame, bg="#34495E", height=2)
        separator.pack(fill="x", padx=10, pady=5)

        # Định nghĩa danh sách nút bấm (Key ứng với tên màn hình, Value là nhãn hiển thị)
        menu_items = [
            ("Analyze", "Phân tích mẫu đơn"),
            ("Family", "Quản lý họ mã độc"),
            ("Generate", "Cấu hình sinh luật"),
            ("Monitor", "Theo dõi Log ngầm"),
            ("Validate", "Kiểm thử luật YARA"),
            ("AnalysisSuite", "Family DNA Lab"),
            ("Reports", "Quản lý báo cáo"),
            ("WebMode", "Chế độ Web Mode")
        ]

        for screen_key, label_text in menu_items:
            btn = tk.Button(
                self.sidebar_frame,
                text=label_text,
                font=("Helvetica", 10),
                fg="#FFFFFF", bg="#34495E",
                activebackground="#1ABC9C", activeforeground="#FFFFFF",
                bd=0, height=2, cursor="hand2",
                command=lambda k=screen_key: self.show_screen(k)
            )
            btn.pack(fill="x", padx=10, pady=4)

        # Thông tin phiên bản dưới đáy Sidebar
        version_label = tk.Label(
            self.sidebar_frame, 
            text="Đồ Án Tốt Nghiệp v1.0\n2026", 
            fg="#7F8C8D", bg="#2C3E50", 
            font=("Helvetica", 8, "italic")
        )
        version_label.pack(side="bottom", pady=10)

    def _init_all_screens(self):
        """Khởi tạo toàn bộ các đối tượng Screen và nhét vào content_frame"""
        self.screens["Analyze"] = AnalyzeScreen(self.content_frame)
        self.screens["Family"] = FamilyScreen(self.content_frame)
        self.screens["Generate"] = GenerateScreen(self.content_frame)
        self.screens["Monitor"] = MonitorScreen(self.content_frame)
        self.screens["Validate"] = ValidateScreen(self.content_frame)
        self.screens["AnalysisSuite"] = AnalysisSuiteScreen(self.content_frame)
        self.screens["Reports"] = ReportsScreen(self.content_frame)
        self.screens["WebMode"] = WebModeScreen(self.content_frame)

    def show_screen(self, screen_key: str):
        """Ẩn màn hình hiện tại và hoán đổi màn hình được chọn lên phía trước"""
        if screen_key not in self.screens:
            return

        # Ẩn màn hình cũ
        if self.current_screen:
            self.current_screen.pack_forget()

        # Hiện màn hình mới
        self.current_screen = self.screens[screen_key]
        self.current_screen.pack(fill="both", expand=True)