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
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta name="theme-color" content="#000000">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <title>Alex TikTok Downloader Pro - Web Glass Edition</title>
    <link href="https://fonts.googleapis.com/css2?family=Kantumruy+Pro:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Kantumruy Pro', sans-serif;
        }

        html, body {
            width: 100%;
            height: 100vh;
            overflow: hidden;
            background-color: #000000;
        }

        body {
            display: flex;
            justify-content: center;
            align-items: center;
            background-image: url('https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=1920&auto=format&fit=crop');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            position: relative;
        }

        @keyframes rgbGlow {
            0% { filter: hue-rotate(0deg); }
            100% { filter: hue-rotate(360deg); }
        }

        /* 1. ស៊ុមភ្លើង RGB ព័ទ្ធជុំវិញគៀនអេក្រង់ទាំងមូលខាងក្រៅ */
        body::before {
            content: "";
            position: absolute;
            inset: 0px;
            border: 4px solid transparent;
            background: linear-gradient(45deg, #ff0055, #ff7700, #ffee00, #00ff66, #00ffff, #3366ff, #aa00ff) border-box;
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            animation: rgbGlow 4s linear infinite;
            pointer-events: none;
            z-index: 100;
        }

        /* 2. ផ្ទាំងកញ្ចក់ថ្លាធំនៅកណ្ដាល មានស៊ុមខ្សែ RGB រត់ព័ទ្ធជុំវិញយ៉ាងច្បាស់ */
        .glass-container {
            width: 90%;
            max-width: 420px;
            padding: 22px 18px;
            border-radius: 18px;
            background: rgba(15, 12, 30, 0.2);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            border: 2px solid transparent;
            position: relative;
            background-clip: padding-box;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
            text-align: center;
            color: white;
            z-index: 10;
        }

        .glass-container::after {
            content: "";
            position: absolute;
            inset: -3px;
            border-radius: 20px;
            background: linear-gradient(45deg, #ff0055, #ff7700, #ffee00, #00ff66, #00ffff, #3366ff, #aa00ff);
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            animation: rgbGlow 4s linear infinite;
            pointer-events: none;
        }

        h1 {
            font-size: 19px;
            margin-bottom: 12px;
            text-shadow: 0 2px 8px rgba(0,0,0,0.9);
        }

        .top-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            background: rgba(255, 255, 255, 0.05);
            padding: 7px 10px;
            border-radius: 10px;
            margin-bottom: 14px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .badge {
            font-size: 11px;
            font-weight: 600;
            color: #fbbf24;
        }

        /* 3. ប៊ូតុងប្ដូរ Background ថ្លាដូចកញ្ចក់ មានស៊ុមខ្សែ RGB តូចរត់ព័ទ្ធជុំវិញ */
        .settings-btn {
            background: rgba(15, 12, 30, 0.1);
            backdrop-filter: blur(4px);
            -webkit-backdrop-filter: blur(4px);
            color: white;
            border: 2px solid transparent;
            border-radius: 8px;
            padding: 6px 12px;
            cursor: pointer;
            font-size: 11px;
            font-weight: 600;
            position: relative;
            background-clip: padding-box;
            transition: 0.3s;
        }

        .settings-btn::after {
            content: "";
            position: absolute;
            inset: -2px;
            border-radius: 10px;
            background: linear-gradient(45deg, #ff0055, #ff7700, #ffee00, #00ff66, #00ffff, #3366ff, #aa00ff);
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            animation: rgbGlow 4s linear infinite;
            pointer-events: none;
        }

        input[type="text"] {
            width: 100%;
            padding: 12px 14px;
            border-radius: 10px;
            background: rgba(10, 8, 20, 0.3);
            border: 1.5px solid rgba(255, 255, 255, 0.3);
            color: white;
            font-size: 13px;
            outline: none;
            margin-bottom: 12px;
            transition: 0.3s;
        }

        input[type="text"]:focus {
            border-color: #00ffff;
            box-shadow: 0 0 12px rgba(0, 255, 255, 0.4);
        }

        /* 4. ប៊ូតុង Download ថ្លាដូចកញ្ចក់ មានស៊ុមខ្សែ RGB តូចរត់ព័ទ្ធជុំវិញ */
        .download-btn {
            width: 100%;
            padding: 12px;
            border-radius: 10px;
            background: rgba(15, 12, 30, 0.1);
            backdrop-filter: blur(4px);
            -webkit-backdrop-filter: blur(4px);
            color: white;
            font-size: 15px;
            font-weight: 700;
            border: 2px solid transparent;
            position: relative;
            background-clip: padding-box;
            cursor: pointer;
            transition: 0.3s;
            box-shadow: 0 0 15px rgba(0, 255, 255, 0.15);
            margin-bottom: 12px;
        }

        .download-btn::after {
            content: "";
            position: absolute;
            inset: -2px;
            border-radius: 12px;
            background: linear-gradient(45deg, #ff0055, #ff7700, #ffee00, #00ff66, #00ffff, #3366ff, #aa00ff);
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            animation: rgbGlow 4s linear infinite;
            pointer-events: none;
        }

        .download-btn:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
        }

        .download-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .progress-wrapper {
            width: 100%;
            height: 9px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 6px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.1);
            margin-bottom: 8px;
        }

        .progress-fill {
            height: 100%;
            width: 0%;
            background: linear-gradient(90deg, #7b2cbf, #00ffff);
            transition: width 0.3s ease;
        }

        .status-pill {
            display: inline-block;
            background: rgba(0, 0, 0, 0.2);
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 11px;
            color: #cbd5e1;
            margin-bottom: 6px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .result-container {
            display: flex;
            flex-direction: column;
            gap: 6px;
            margin-top: 8px;
            max-height: 130px;
            overflow-y: auto;
        }

        .save-link {
            display: block;
            background: rgba(16, 185, 129, 0.25);
            color: white;
            padding: 9px;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 12px;
            border: 1px solid rgba(16, 185, 129, 0.5);
            box-shadow: 0 3px 10px rgba(16, 185, 129, 0.15);
            transition: 0.3s;
        }

        .save-link:hover {
            background: rgba(16, 185, 129, 0.5);
        }

        #bgFileInput { display: none; }
    </style>
</head>
<body>

    <div class="glass-container">
        <h1>🎵 Alex TikTok Downloader Pro</h1>
        
        <div class="top-bar">
            <span class="badge">✨ No Watermark • Photo & Video HD ✨</span>
            <button class="settings-btn" onclick="document.getElementById('bgFileInput').click()">⚙️ ប្ដូរ Background</button>
            <input type="file" id="bgFileInput" accept="image/png, image/jpeg, image/jpg" onchange="changeBackground(event)">
        </div>

        <input type="text" id="urlInput" placeholder="បញ្ចូល Link វីដេអូ ឬ រូបភាព TikTok នៅទីនេះ...">
        
        <button class="download-btn" id="dlBtn" onclick="startDownload()">ទាញយក (Download)</button>

        <div class="progress-wrapper">
            <div class="progress-fill" id="progressBar"></div>
        </div>

        <div>
            <div class="status-pill" id="statusPill">ស្ថានភាព៖ រង់ចាំ</div>
        </div>
        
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
            document.getElementById('statusPill').innerText = "ស្ថានភាព៖ កំពុងតភ្ជាប់...";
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
                            document.getElementById('statusPill').innerText = "ស្ថានភាព៖ " + statusData.message;

                            if (statusData.status === 'done') {
                                clearInterval(interval);
                                document.getElementById('progressBar').style.width = "100%";
                                document.getElementById('dlBtn').disabled = false;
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
                            }
                        });
                }, 1000);
            })
            .catch(err => {
                document.getElementById('dlBtn').disabled = false;
                document.getElementById('progressBar').style.width = "0%";
                document.getElementById('statusPill').innerText = "ស្ថានភាព៖ កំហុសប្រព័ន្ធ";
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
            if 'entries' in info:
                for entry in info['entries']:
                    filename = ydl.prepare_filename(entry)
                    if os.path.exists(filename):
                        file_list.append({"type": "photo", "filepath": filename})
            else:
                filename = ydl.prepare_filename(info)
                if os.path.exists(filename):
                    file_list.append({"type": "video", "filepath": filename})
                else:
                    for f in os.listdir(DOWNLOAD_FOLDER):
                        if f.startswith(task_id):
                            file_list.append({"type": "video", "filepath": os.path.join(DOWNLOAD_FOLDER, f)})
                            break

            if file_list:
                tasks[task_id]["files"] = file_list
                tasks[task_id]["status"] = "done"
                tasks[task_id]["message"] = "រួចរាល់ (ជោគជ័យ)"
            else:
                raise Exception("រកមិនឃើញ File ទេ។")

    except Exception as e:
        tasks[task_id]["status"] = "error"
        tasks[task_id]["message"] = f"បរាជ័យ"

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/start_download', methods=['POST'])
def start_download():
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({"error": "សូមបញ្ចូល Link"}), 400
        
    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        "status": "downloading",
        "message": "កំពុងដំណើរការ...",
        "files": []
    }
    threading.Thread(target=download_worker, args=(task_id, url), daemon=True).start()
    return jsonify({"task_id": task_id})

@app.route('/status/<task_id>')
def status(task_id):
    return jsonify(tasks.get(task_id, {"status": "error", "message": "កំហុស"}))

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
