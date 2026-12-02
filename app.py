import os
import uuid
import threading
from flask import Flask, render_template_string, request, jsonify, send_file
from yt_dlp import YoutubeDL

app = Flask(__name__)

DOWNLOAD_FOLDER = "temp_downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

tasks = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="km">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Alex TikTok Downloader Pro - Web Glass Edition</title>
    <link href="https://fonts.googleapis.com/css2?family=Kantumruy+Pro:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Kantumruy Pro', sans-serif;
        }

        body {
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            background-image: url('https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?q=80&w=1964&auto=format&fit=crop');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            padding: 15px;
            position: relative;
        }

        /* ស៊ុមភ្លើង RGB ៧ ពណ៌រត់ជុំវិញអេក្រង់ */
        body::before {
            content: "";
            position: fixed;
            inset: 0;
            border: 5px solid transparent;
            background: linear-gradient(45deg, #ff0055, #ff7700, #ffee00, #00ff66, #00ffff, #3366ff, #aa00ff) border-box;
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            animation: rgbGlow 4s linear infinite;
            pointer-events: none;
            z-index: 100;
        }

        @keyframes rgbGlow {
            0% { filter: hue-rotate(0deg); }
            100% { filter: hue-rotate(360deg); }
        }

        /* ប្រអប់កញ្ចក់ថ្លាពិតៗ (Glassmorphism) */
        .glass-container {
            width: 100%;
            max-width: 550px;
            padding: 30px 25px;
            border-radius: 20px;
            background: rgba(18, 12, 36, 0.4);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 2px solid #00ffff;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
            text-align: center;
            color: white;
            animation: borderPulse 4s linear infinite;
        }

        @keyframes borderPulse {
            0% { border-color: #ff0055; box-shadow: 0 0 20px rgba(255, 0, 85, 0.4); }
            25% { border-color: #00ff66; box-shadow: 0 0 20px rgba(0, 255, 102, 0.4); }
            50% { border-color: #00ffff; box-shadow: 0 0 20px rgba(0, 255, 255, 0.4); }
            75% { border-color: #aa00ff; box-shadow: 0 0 20px rgba(170, 0, 255, 0.4); }
            100% { border-color: #ff0055; box-shadow: 0 0 20px rgba(255, 0, 85, 0.4); }
        }

        h1 {
            font-size: 22px;
            margin-bottom: 15px;
            text-shadow: 0 2px 10px rgba(0,0,0,0.8);
        }

        .top-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
            background: rgba(255, 255, 255, 0.08);
            padding: 8px 14px;
            border-radius: 12px;
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.15);
        }

        .badge {
            font-size: 12px;
            font-weight: 600;
            color: #00ffff;
        }

        .settings-btn {
            background: rgba(123, 44, 191, 0.65);
            color: white;
            border: 1px solid #00ffff;
            padding: 6px 12px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 600;
            transition: 0.3s;
        }

        .settings-btn:hover {
            background: #3a86ff;
            box-shadow: 0 0 12px #00ffff;
        }

        input[type="text"] {
            width: 100%;
            padding: 14px 16px;
            border-radius: 12px;
            background: rgba(15, 12, 30, 0.55);
            border: 2px solid #8a2be2;
            color: white;
            font-size: 14px;
            outline: none;
            margin-bottom: 18px;
            transition: 0.3s;
        }

        input[type="text"]:focus {
            border-color: #00ffff;
            box-shadow: 0 0 15px rgba(0, 255, 255, 0.5);
        }

        .download-btn {
            width: 75%;
            padding: 13px;
            border-radius: 12px;
            background: rgba(123, 44, 191, 0.6);
            color: white;
            font-size: 15px;
            font-weight: 700;
            border: 2px solid #00ffff;
            cursor: pointer;
            transition: 0.3s;
            margin-bottom: 20px;
        }

        .download-btn:hover:not(:disabled) {
            background: rgba(58, 134, 255, 0.85);
            box-shadow: 0 0 20px #00ffff;
        }

        .download-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .progress-wrapper {
            width: 100%;
            height: 15px;
            background: rgba(0, 0, 0, 0.5);
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.2);
            margin-bottom: 12px;
        }

        .progress-fill {
            height: 100%;
            width: 0%;
            background: linear-gradient(90deg, #7b2cbf, #00ffff);
            transition: width 0.3s ease;
        }

        .info-pill {
            display: inline-block;
            background: rgba(0, 0, 0, 0.45);
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 12px;
            color: #00ffff;
            font-weight: 600;
            margin-bottom: 8px;
            border: 1px solid rgba(0, 255, 255, 0.2);
        }

        .status-text {
            font-size: 12px;
            color: #e0aaff;
            text-shadow: 0 1px 4px rgba(0,0,0,0.9);
            margin-bottom: 15px;
        }

        .result-container {
            display: flex;
            flex-direction: column;
            gap: 10px;
            margin-top: 15px;
            max-height: 200px;
            overflow-y: auto;
        }

        .save-link {
            display: block;
            background: linear-gradient(90deg, #00b4d8, #0077b6);
            color: white;
            padding: 10px 14px;
            border-radius: 10px;
            text-decoration: none;
            font-weight: 600;
            font-size: 13px;
            border: 1px solid #90e0ef;
            transition: 0.3s;
        }

        .save-link:hover {
            background: linear-gradient(90deg, #0077b6, #03045e);
            box-shadow: 0 0 12px #00ffff;
        }

        #bgFileInput { display: none; }
    </style>
</head>
<body>

    <div class="glass-container">
        <h1>🎵 Alex TikTok Downloader Pro</h1>
        
        <div class="top-bar">
            <span class="badge">✨ Video & Photo Slideshow ✨</span>
            <button class="settings-btn" onclick="document.getElementById('bgFileInput').click()">⚙️ ប្ដូរ Background</button>
            <input type="file" id="bgFileInput" accept="image/png, image/jpeg, image/jpg" onchange="changeBackground(event)">
        </div>

        <input type="text" id="urlInput" placeholder="បញ្ចូល Link វីដេអូ ឬ រូបភាព TikTok នៅទីនេះ...">
        
        <button class="download-btn" id="dlBtn" onclick="startDownload()">ទាញយក (Download)</button>

        <div class="progress-wrapper">
            <div class="progress-fill" id="progressBar"></div>
        </div>

        <div>
            <div class="info-pill" id="progressInfo">ស្ថានភាព៖ រួចរាល់</div>
        </div>
        <div class="status-text" id="statusText">ប្រព័ន្ធទាញយកដំណើរការធម្មតា...</div>
        
        <div class="result-container" id="resultContainer"></div>
    </div>

    <script>
        window.onload = function() {
            const savedBg = localStorage.getItem('alex_custom_bg');
            if (savedBg) {
                document.body.style.backgroundImage = `url('${savedBg}')`;
            }
        };

        function changeBackground(event) {
            const file = event.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const imgData = e.target.result;
                    document.body.style.backgroundImage = `url('${imgData}')`;
                    try {
                        localStorage.setItem('alex_custom_bg', imgData);
                    } catch (err) {}
                };
                reader.readAsDataURL(file);
            }
        }

        function startDownload() {
            const url = document.getElementById('urlInput').value.trim();
            if (!url) {
                alert("សូមបញ្ចូល Link TikTok ជាមុនសិន!");
                return;
            }

            document.getElementById('dlBtn').disabled = true;
            document.getElementById('resultContainer').innerHTML = '';
            document.getElementById('statusText').innerText = "កំពុងតភ្ជាប់ទៅកាន់ TikTok...";
            document.getElementById('statusText').style.color = "#00ffff";
            document.getElementById('progressBar').style.width = "40%";

            fetch('/start_download', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url })
            })
            .then(res => res.json())
            .then(data => {
                if (!data.task_id) {
                    throw new Error(data.error || "មានបញ្ហាពេលចាប់ផ្ដើម");
                }
                const taskId = data.task_id;
                const interval = setInterval(() => {
                    fetch(`/status/${taskId}`)
                        .then(res => res.json())
                        .then(statusData => {
                            document.getElementById('statusText').innerText = statusData.message;

                            if (statusData.status === 'done') {
                                clearInterval(interval);
                                document.getElementById('progressBar').style.width = "100%";
                                document.getElementById('dlBtn').disabled = false;
                                document.getElementById('statusText').style.color = "#00ff66";
                                document.getElementById('urlInput').value = "";

                                let html = '';
                                statusData.files.forEach((file, index) => {
                                    const label = file.type === 'photo' 
                                        ? `🖼️ ទាញយករូបភាពទី ${index + 1} (HD)` 
                                        : `🎬 ទាញយកវីដេអូ No Watermark (HD)`;
                                    html += `<a class="save-link" href="/get_file/${taskId}/${index}" target="_blank">${label}</a>`;
                                });
                                document.getElementById('resultContainer').innerHTML = html;

                            } else if (statusData.status === 'error') {
                                clearInterval(interval);
                                document.getElementById('progressBar').style.width = "0%";
                                document.getElementById('dlBtn').disabled = false;
                                document.getElementById('statusText').style.color = "#ff4d4d";
                            }
                        });
                }, 1000);
            })
            .catch(err => {
                document.getElementById('dlBtn').disabled = false;
                document.getElementById('progressBar').style.width = "0%";
                document.getElementById('statusText').innerText = "កំហុស៖ " + err.message;
                document.getElementById('statusText').style.color = "#ff4d4d";
            });
        }
    </script>
</body>
</html>
"""

def download_worker(task_id, url):
    try:
        tasks[task_id]["message"] = "កំពុងទាញទិន្នន័យពី TikTok..."
        out_tmpl = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_%(title)s.%(ext)s")
        ydl_opts = {
            'format': 'best',
            'outtmpl': out_tmpl,
            'quiet': True,
            'no_warnings': True,
        }
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            
            file_list = []
            # ករណីជា Slideshow រូបភាពច្រើនសន្លឹក
            if 'entries' in info:
                for entry in info['entries']:
                    filename = ydl.prepare_filename(entry)
                    if os.path.exists(filename):
                        file_list.append({"type": "photo", "filepath": filename})
            else:
                # ករណីជាវីដេអូធម្មតា
                filename = ydl.prepare_filename(info)
                if os.path.exists(filename):
                    file_list.append({"type": "video", "filepath": filename})
                else:
                    # បើរក file មេមិនឃើញ ឆែករកไฟล์สำรอง
                    for f in os.listdir(DOWNLOAD_FOLDER):
                        if f.startswith(task_id):
                            file_list.append({"type": "video", "filepath": os.path.join(DOWNLOAD_FOLDER, f)})
                            break

            if file_list:
                tasks[task_id]["files"] = file_list
                tasks[task_id]["status"] = "done"
                tasks[task_id]["message"] = "ទាញយកជោគជ័យ! សូមចុចប៊ូតុងខាងក្រោមដើម្បីរក្សាទុក"
            else:
                raise Exception("រកមិនឃើញ File សម្រាប់ Download ទេ។")

    except Exception as e:
        tasks[task_id]["status"] = "error"
        tasks[task_id]["message"] = f"មានបញ្ហា៖ {str(e)}"

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/start_download', methods=['POST'])
def start_download():
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({"error": "សូមបញ្ចូល Link ជាមុនសិន"}), 400
        
    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        "status": "downloading",
        "message": "កំពុងតភ្ជាប់...",
        "files": []
    }
    threading.Thread(target=download_worker, args=(task_id, url), daemon=True).start()
    return jsonify({"task_id": task_id})

@app.route('/status/<task_id>')
def status(task_id):
    return jsonify(tasks.get(task_id, {"status": "error", "message": "រកមិនឃើញទិន្នន័យ"}))

@app.route('/get_file/<task_id>/<int:file_index>')
def get_file(task_id, file_index):
    task = tasks.get(task_id)
    if task and "files" in task and len(task["files"]) > file_index:
        file_info = task["files"][file_index]
        filepath = file_info["filepath"]
        if os.path.exists(filepath):
            clean_name = os.path.basename(filepath).split("_", 1)[-1]
            return send_file(filepath, as_attachment=True, download_name=clean_name)
    return "File not found", 404

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
