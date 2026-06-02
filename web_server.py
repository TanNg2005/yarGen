import os
import sys
import time
import json
import argparse
from flask import Flask, render_template_string, Response, request, jsonify

# Tích hợp trọn vẹn các module tầng core đã viết ở các bước trước
from core.state import AppState
from core.sample_analyzer import SampleAnalyzer
from core.family_signature import FamilySignatureGenerator
from core.yara_engine import YaraEngine
from core.runner import BackgroundRunner
from core.quality_gate import RuleDoctor

app = Flask(__name__)

# Khởi tạo các đối tượng điều phối lõi
state = AppState()
analyzer = SampleAnalyzer()
sig_generator = FamilySignatureGenerator()
yara_engine = YaraEngine()
runner = BackgroundRunner()
doctor = RuleDoctor()

HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Malware YARA Family Generator - Web Dashboard</title>
    <style>
        :root {
            --bg-main: #0F172A;
            --bg-card: #1E293B;
            --text-main: #F8FAFC;
            --text-muted: #94A3B8;
            --accent: #10B981;
            --accent-hover: #059669;
            --danger: #EF4444;
            --console-bg: #020617;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: var(--bg-main); color: var(--text-main); padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        header { margin-bottom: 30px; border-bottom: 1px solid #334155; padding-bottom: 15px; }
        header h1 { font-size: 24px; color: var(--text-main); }
        header p { font-size: 14px; color: var(--text-muted); margin-top: 5px; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
        .card { background: var(--bg-card); padding: 20px; border-radius: 8px; border: 1px solid #334155; }
        .card h2 { font-size: 16px; margin-bottom: 15px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
        .form-group { margin-bottom: 15px; }
        .form-group label { display: block; font-size: 13px; margin-bottom: 6px; color: var(--text-muted); }
        .form-group input[type="text"] { width: 100%; padding: 10px; background: var(--bg-main); border: 1px solid #334155; border-radius: 4px; color: var(--text-main); font-family: monospace; font-size: 13px; }
        .btn { display: inline-block; padding: 10px 20px; background: var(--accent); color: white; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; font-size: 13px; transition: background 0.2s; }
        .btn:hover { background: var(--accent-hover); }
        .btn-danger { background: var(--danger); }
        .btn-danger:hover { background: #DC2626; }
        .console-box { background: var(--console-bg); border-radius: 6px; padding: 15px; height: 350px; overflow-y: auto; font-family: 'Consolas', monospace; font-size: 12.5px; color: #38BDF8; border: 1px solid #1E293B; line-height: 1.6; }
        .status-badge { inline-block; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; background: #334155; color: var(--text-main); }
        .status-running { background: #1E3A8A; color: #60A5FA; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>AUTOMATED MALWARE YARA SIGNATURE GENERATOR</h1>
            <p>Hệ thống giám sát trích xuất vân tay số và quản lý tác vụ ngầm cục bộ qua môi trường mạng</p>
        </header>

        <div class="grid">
            <div class="card">
                <h2>Cấu hình tác vụ sinh luật nâng cao</h2>
                <div class="form-group">
                    <label>Đường dẫn thư mục họ mẫu độc (Target Family Directory):</label>
                    <input type="text" id="familyDir" placeholder="Ví dụ: D:\\Tai_lieu_hoc_tap\\PhanTichMaDoc\\DOAN\\test_samples\\NetSupport">
                </div>
                <button class="btn" onclick="startYarGenJob()">Khởi Chạy Tiến Trình yarGen Ngầm</button>
                <button class="btn btn-danger" onclick="stopCurrentJob()" style="margin-left: 10px;">Dừng Tác Vụ (Abort)</button>
            </div>

            <div class="card">
                <h2>Trạng thái luồng xử lý ngầm hiện tại</h2>
                <div class="form-group">
                    <span id="statusBadge" class="status-badge">ĐANG CHỜ LỆNH (Idle)</span>
                </div>
                <p id="jobProgress" style="font-size: 13px; color: var(--text-muted);">Sẵn sàng nhận các chỉ thị phân tích tĩnh phi tập trung qua API Polling.</p>
            </div>
        </div>

        <div class="card" style="margin-bottom: 20px;">
            <h2>Nhật ký luồng thời gian thực từ tiến trình con (Real-time Stream Console)</h2>
            <div id="consoleLog" class="console-box">--- Hệ thống Web Console sẵn sàng lắng nghe kênh truyền dữ liệu SSE ---&#10;</div>
        </div>
    </div>

    <script>
        let eventSource = null;

        function startYarGenJob() {
            const dirPath = document.getElementById('familyDir').value.trim();
            if(!dirPath) {
                alert('Vui lòng nhập đường dẫn thư mục họ mẫu độc mục tiêu!');
                return;
            }

            document.getElementById('consoleLog').innerHTML = '[*] Đang gửi chỉ thị kích hoạt tiến trình ngầm lên Server...\\n';
            
            // Gửi chỉ thị kích hoạt tác vụ ngầm thông qua API Endpoint dạng nhận diện POST JSON
            fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ directory: dirPath })
            })
            .then(res => res.json())
            .then(data => {
                if(data.success) {
                    document.getElementById('statusBadge').innerText = 'TIẾN TRÌNH ĐANG CHẠY';
                    document.getElementById('statusBadge').className = 'status-badge status-running';
                    // Kích hoạt lắng nghe dữ liệu stream log liên tục thông qua cổng thời gian thực Server-Sent Events
                    connectSSE();
                } else {
                    alert('Lỗi khởi chạy tác vụ: ' + data.error);
                }
            })
            .catch(err => alert('Lỗi kết nối API máy chủ: ' + err));
        }

        function connectSSE() {
            if(eventSource) { eventSource.close(); }
            
            // Lắng nghe cổng stream log thời gian thực phi chặn (Non-blocking real-time event streaming)
            eventSource = new EventSource('/events/stream');
            
            eventSource.onmessage = function(event) {
                const consoleLog = document.getElementById('consoleLog');
                consoleLog.innerHTML += event.data + '\\n';
                consoleLog.scrollTop = consoleLog.scrollHeight; // Tự động cuộn đáy (Autoscroll)
            };

            eventSource.onerror = function() {
                document.getElementById('statusBadge').innerText = 'ĐANG CHỜ LỆNH (Idle)';
                document.getElementById('statusBadge').className = 'status-badge';
                if(eventSource) { eventSource.close(); }
            };
        }

        function stopCurrentJob() {
            fetch('/api/abort', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                alert(data.message);
                document.getElementById('statusBadge').innerText = 'ĐANG CHỜ LỆNH (Idle)';
                document.getElementById('statusBadge').className = 'status-badge';
                if(eventSource) { eventSource.close(); }
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index_dashboard():
    """Trả về giao diện trang điều khiển Dashboard hợp nhất dạng mẫu văn bản chuỗi"""
    return render_template_string(HTML_DASHBOARD)


@app.route('/api/generate', methods=['POST'])
def api_generate_yargen():
    """API Endpoint nhận chỉ thị kích hoạt tiến trình ngầm yarGen.py"""
    req_data = request.get_json() or {}
    target_dir = req_data.get("directory", "").strip()

    if not target_dir or not os.path.exists(target_dir):
        return jsonify({"success": False, "error": "Đường dẫn thư mục không hợp lệ hoặc không tồn tại trên hệ thống máy chủ."})

    # Cập nhật trạng thái thư mục đích vào AppState dùng chung
    state.selected_family_dir = target_dir
    family_name = os.path.basename(target_dir.rstrip(r"\/"))
    output_rule_path = os.path.join(state.rules_dir, f"web_yargen_{family_name}.yar")

    # Xây dựng câu lệnh CLI gọi tiến trình con ngầm hệt như trên bản Desktop GUI
    cmd = [
        "python",
        os.path.join(state.base_dir, "yarGen.py"),
        "-m", target_dir,
        "--output", output_rule_path,
        "--nosimple",
        "--nomagic"
    ]

    # Đẩy lệnh sang tầng core/runner xử lý bất đồng bộ, tránh nghẽn vòng lặp Flask
    success = runner.start_task(cmd, cwd=state.base_dir)
    if success:
        return jsonify({"success": True, "message": "Tiến trình ngầm yarGen kích hoạt thành công!"})
    else:
        return jsonify({"success": False, "error": "Tác vụ nền đang bận hoặc cấu hình Python lỗi."})


@app.route('/api/abort', methods=['POST'])
def api_abort_task():
    """API Endpoint tiếp nhận lệnh hủy khẩn cấp tiến trình chạy ngầm"""
    runner.terminate_current_task()
    return jsonify({"success": True, "message": "Đã gửi lệnh ngắt tiến trình con lên hệ thống máy chủ cục bộ."})


@app.route('/events/stream')
def event_log_streaming():
    """
    Kênh truyền dữ liệu Server-Sent Events (SSE) thời gian thực phi chặn.
    Liên tục theo dõi bộ đệm log toàn cục AppState và "đẩy" (push) dữ liệu xuống trình duyệt.
    """
    def log_event_generator():
        last_sent_index = 0
        state.append_log("[INFO] Kênh truyền dữ liệu thời gian thực SSE được thiết lập kết nối thành công.")
        
        while True:
            # Vòng lặp kiểm tra log mới liên tục phi chặn
            current_logs = state.get_logs()
            current_len = len(current_logs)
            
            if current_len > last_sent_index:
                new_lines = current_logs[last_sent_index:]
                for line in new_lines:
                    # Quy chuẩn định dạng dữ liệu SSE bắt buộc phải bắt đầu bằng cụm từ "data: "
                    yield f"data: {line}\n\n"
                last_sent_index = current_len
            
            # Nếu tiến trình con đã dừng và không còn log mới phát sinh, đóng kênh truyền
            if not runner.is_running() and current_len == last_sent_index:
                yield "data: --- Tác vụ ngầm kết thúc. Ngắt luồng stream log SSE tự động. ---\n\n"
                break
                
            time.sleep(0.4) # Tránh nghẽn thread xử lý hoặc quá tải tài nguyên CPU máy chủ

    return Response(log_event_generator(), mimetype='text/event-stream')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Kích hoạt Local Web Server cho dự án.")
    parser.add_argument('--host', type=str, default='127.0.0.1', help='Địa chỉ IP Host')
    parser.add_argument('--port', type=int, default=8088, help='Cổng Port kết nối')
    args = parser.parse_args()

    print(f"[*] Khởi động máy chủ Malware YARA Generator Web Server...")
    print(f"[*] Địa chỉ truy cập cục bộ: http://{args.host}:{args.port}")
    
    # Kích hoạt Flask Server (Tắt cờ debug hoặc reload tự động khi chạy đa luồng để tránh xung đột Singleton State)
    app.run(host=args.host, port=args.port, debug=False, threaded=True)