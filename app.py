import os
import uuid
import threading
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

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

        /* 1. ស៊ុមភ្លើង RGB ព័ទ្ធជុំវិញគៀនអេក្រង់ទាំងមូល */
        body::before {
            content: "";
            position: absolute;
            inset: 0px;
            border: 4px solid #ff0055;
            box-shadow: inset 0 0 15px #00ffff, 0 0 15px #ff0055;
            animation: rgbGlow 4s linear infinite;
            pointer-events: none;
            z-index: 100;
        }

        /* 2. ផ្ទាំងកញ្ចក់ថ្លា នៅកណ្ដាល មានស៊ុមភ្លើង RGB រត់ព័ទ្ធជុំវិញយ៉ាងច្បាស់ */
        .glass-container {
            width: 90%;
            max-width: 420px;
            padding: 22px 18px;
            border-radius: 18px;
            background: rgba(15, 12, 30, 0.25);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            border: 2px solid #00ffff;
            box-shadow: 0 0 20px rgba(0, 255, 255, 0.5), 0 8px 32px rgba(0, 0, 0, 0.6);
            animation: rgbGlow 4s linear infinite;
            text-align: center;
            color: white;
            z-index: 10;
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

        /* 3. ប៊ូតុងប្ដូរ Background ថ្លាដូចកញ្ចក់ មានស៊ុមភ្លើង RGB រត់ព័ទ្ធជុំវិញ */
        .settings-btn {
            background: rgba(15, 12, 30, 0.2);
            backdrop-filter: blur(4px);
            -webkit-backdrop-filter: blur(4px);
            color: white;
            border: 1.5px solid #ff0055;
            box-shadow: 0 0 10px rgba(255, 0, 85, 0.5);
            animation: rgbGlow 4s linear infinite;
            border-radius: 8px;
            padding: 6px 12px;
            cursor: pointer;
            font-size: 11px;
            font-weight: 600;
            transition: 0.3s;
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

        /* 4. ប៊ូតុង Download ថ្លាដូចកញ្ចក់ មានស៊ុមភ្លើង RGB រត់ព័ទ្ធជុំវិញយ៉ាងស្រស់ស្អាត */
        .download-btn {
            width: 100%;
            padding: 12px;
            border-radius: 10px;
            background: rgba(15, 12, 30, 0.2);
            backdrop-filter: blur(4px);
            -webkit-backdrop-filter: blur(4px);
            color: white;
            font-size: 15px;
            font-weight: 700;
            border: 2px solid #00ff66;
            box-shadow: 0 0 15px rgba(0, 255, 102, 0.5);
            animation: rgbGlow 4s linear infinite;
            cursor: pointer;
            transition: 0.3s;
            margin-bottom: 12px;
        }

        .download-btn:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 0 25px rgba(0, 255, 255, 0.8);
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

        .save-btn-item {
            display: block;
            width: 100%;
            background: rgba(16, 185, 129, 0.3);
            color: white;
            padding: 10px;
            border-radius: 8px;
            text-align: center;
            font-weight: 600;
            font-size: 12px;
            border: 1px solid rgba(16, 185, 129, 0.6);
            box-shadow: 0 3px 10px rgba(16, 185, 129, 0.2);
            cursor: pointer;
            transition: 0.3s;
        }

        .save-btn-item:hover {
            background: rgba(16, 185, 129, 0.6);
        }

        #bgFileInput { display: none; }
    </style>
</head>
<body>

    <div class="glass-container">
        <h1>🎵 Alex TikTok Downloader Pro</h1>
        
        <div class="top-bar">
            <span class="badge">✨ No Watermark • Photo, Video & Story ✨</span>
            <button class="settings-btn" onclick="document.getElementById('bgFileInput').click()">⚙️ ប្ដូរ Background</button>
            <input type="file" id="bgFileInput" accept="image/png, image/jpeg, image/jpg" onchange="changeBackground(event)">
        </div>

        <input type="text" id="urlInput" placeholder="បញ្ចូល Link វីដេអូ រូបភាព ឬ Story TikTok...">
        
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

        async function downloadFileDirectly(fileUrl, fileName) {
            try {
                document.getElementById('statusPill').innerText = "ស្ថានភាព៖ កំពុងទាញយកចូល File...";
                const response = await fetch(fileUrl);
                const blob = await response.blob();
                const blobUrl = window.URL.createObjectURL(blob);
                
                const a = document.createElement('a');
                a.href = blobUrl;
                a.download = fileName;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(blobUrl);
                
                document.getElementById('statusPill').innerText = "ស្ថានភាព៖ រួចរាល់ (បានទាញយករួចរាល់)!";
            } catch (err) {
                // បើติด CORS គឺបញ្ជូនឱ្យបើកតំណភ្ជាប់ជំនួសវិញ
                window.open(fileUrl, '_blank');
            }
        }

        async function startDownload() {
            const url = document.getElementById('urlInput').value.trim();
            if (!url) {
                alert("សូមបញ្ចូល Link TikTok ជាមុនសិន!");
                return;
            }

            document.getElementById('dlBtn').disabled = true;
            document.getElementById('resultContainer').innerHTML = '';
            document.getElementById('statusPill').innerText = "ស្ថានភាព៖ កំពុងតភ្ជាប់ទៅកាន់ TikTok...";
            document.getElementById('progressBar').style.width = "50%";

            try {
                const response = await fetch(`https://www.tikwm.com/api/?url=${encodeURIComponent(url)}`);
                const resData = await response.json();

                if (resData.code === 0 && resData.data) {
                    const data = resData.data;
                    document.getElementById('progressBar').style.width = "100%";
                    document.getElementById('statusPill').innerText = "ស្ថានភាព៖ រកឃើញទិន្នន័យ (ចុចដើម្បីរក្សាទុក)";
                    document.getElementById('dlBtn').disabled = false;
                    document.getElementById('urlInput').value = "";

                    let html = '';
                    // ពិនិត្យមើលរូបភាព (Photos/Slideshow)
                    if (data.images && data.images.length > 0) {
                        data.images.forEach((imgUrl, index) => {
                            html += `<button class="save-btn-item" onclick="downloadFileDirectly('${imgUrl}', 'TikTok_Photo_${index + 1}.jpg')">🖼️ រក្សាទុករូបភាពទី ${index + 1} (HD)</button>`;
                        });
                    } else {
                        // វីដេអូ ឬ Story
                        const videoUrl = data.play || data.wmplay;
                        if (videoUrl) {
                            html += `<button class="save-btn-item" onclick="downloadFileDirectly('${videoUrl}', 'TikTok_Video_NoWatermark.mp4')">🎬 រក្សាទុកវីដេអូ / Story No Watermark (HD)</button>`;
                        }
                    }

                    if (html) {
                        document.getElementById('resultContainer').innerHTML = html;
                    } else {
                        throw new Error("រកមិនឃើញ Link សម្រាប់ Download ទេ។");
                    }

                } else {
                    throw new Error("Link នេះមិនអាចទាញយកបានទេ (អាចជា Private ឬខុសទម្រង់)។");
                }

            } catch (err) {
                document.getElementById('progressBar').style.width = "0%";
                document.getElementById('dlBtn').disabled = false;
                document.getElementById('statusPill').innerText = "ស្ថានភាព៖ បរាជ័យ (សូមព្យាយាម Link ផ្សេង)";
                alert("មានបញ្ហា៖ " + err.message);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
