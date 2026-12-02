import os
from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html lang="km">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Alex TikTok Downloader Pro</title>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Kantumruy+Pro:wght@400;600;700&display=swap');
            * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Kantumruy Pro', sans-serif; }
            body {
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                background-image: url('https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1080&q=80');
                background-size: cover;
                background-position: center;
                transition: background-image 0.5s ease-in-out;
                padding: 20px;
                color: #fff;
            }
            .card {
                background: rgba(15, 20, 30, 0.78);
                backdrop-filter: blur(12px);
                -webkit-backdrop-filter: blur(12px);
                border: 1.5px solid rgba(56, 189, 248, 0.4);
                box-shadow: 0 0 25px rgba(139, 92, 246, 0.35);
                border-radius: 20px;
                padding: 28px 22px;
                width: 100%;
                max-width: 420px;
                text-align: center;
            }
            h1 {
                font-size: 22px;
                font-weight: 700;
                margin-bottom: 16px;
                text-shadow: 0 2px 10px rgba(0,0,0,0.5);
            }
            .sub-box {
                background: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 14px;
                padding: 14px;
                margin-bottom: 18px;
                text-align: left;
            }
            .badge {
                color: #fbbf24;
                font-size: 13px;
                font-weight: 600;
                margin-bottom: 10px;
                display: block;
            }
            .bg-btn {
                background: rgba(139, 92, 246, 0.25);
                border: 1px solid #a855f7;
                color: #fff;
                padding: 7px 14px;
                border-radius: 10px;
                font-size: 13px;
                cursor: pointer;
                transition: 0.3s;
            }
            .bg-btn:hover { background: rgba(139, 92, 246, 0.5); }
            input {
                width: 100%;
                padding: 14px;
                border-radius: 12px;
                border: 1.5px solid #6366f1;
                background: rgba(15, 23, 42, 0.85);
                color: #fff;
                font-size: 14px;
                margin-bottom: 16px;
                outline: none;
                transition: 0.3s;
            }
            input:focus { border-color: #38bdf8; box-shadow: 0 0 12px rgba(56, 189, 248, 0.4); }
            .dl-btn {
                width: 100%;
                padding: 14px;
                border-radius: 14px;
                border: 1.5px solid #38bdf8;
                background: linear-gradient(90deg, #2563eb, #0ea5e9);
                color: #fff;
                font-size: 16px;
                font-weight: 700;
                cursor: pointer;
                box-shadow: 0 0 18px rgba(14, 165, 233, 0.6);
                transition: 0.3s;
            }
            .dl-btn:hover { transform: translateY(-2px); box-shadow: 0 0 25px rgba(14, 165, 233, 0.9); }
            .progress-bar {
                height: 6px;
                width: 100%;
                background: rgba(255,255,255,0.1);
                border-radius: 10px;
                margin: 20px 0 14px;
                overflow: hidden;
            }
            .progress-fill {
                height: 100%;
                width: 0%;
                background: linear-gradient(90deg, #8b5cf6, #06b6d4);
                transition: width 0.4s ease;
            }
            .status-pill {
                display: inline-block;
                background: rgba(255, 255, 255, 0.1);
                padding: 5px 14px;
                border-radius: 20px;
                font-size: 12px;
                color: #cbd5e1;
                margin-bottom: 8px;
            }
            .status-msg {
                font-size: 13px;
                color: #34d399;
                min-height: 20px;
            }
            .media-grid {
                margin-top: 15px;
                display: flex;
                flex-direction: column;
                gap: 10px;
            }
            .save-link {
                display: block;
                background: linear-gradient(90deg, #10b981, #059669);
                color: white;
                padding: 12px;
                border-radius: 10px;
                text-decoration: none;
                font-weight: 600;
                font-size: 14px;
                box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>🎵 Alex TikTok Downloader Pro</h1>
            <div class="sub-box">
                <span class="badge">✨ No Watermark • Photo & Video HD ✨</span>
                <button class="bg-btn" onclick="changeBg()">⚙️ ប្តូរ Background</button>
            </div>
            <input type="text" id="url" placeholder="បញ្ចូល Link វីដេអូ ឬ រូបភាព TikTok នៅទីនេះ...">
            <button class="dl-btn" onclick="startDownload()">ទាញយក (Download)</button>
            
            <div class="progress-bar"><div class="progress-fill" id="pFill"></div></div>
            <div class="status-pill" id="sPill">ស្ថានភាព: រង់ចាំ</div>
            <div class="status-msg" id="sMsg"></div>
            <div class="media-grid" id="result"></div>
        </div>

        <script>
            const bgs = [
                'https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1080&q=80',
                'https://images.unsplash.com/photo-1617531653332-bd46c24f2068?auto=format&fit=crop&w=1080&q=80',
                'https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=1080&q=80',
                'https://images.unsplash.com/photo-1534447677768-be436bb09401?auto=format&fit=crop&w=1080&q=80'
            ];
            let bgIndex = 0;

            function changeBg() {
                bgIndex = (bgIndex + 1) % bgs.length;
                document.body.style.backgroundImage = `url('${bgs[bgIndex]}')`;
            }

            async function startDownload() {
                const url = document.getElementById('url').value.trim();
                const pFill = document.getElementById('pFill');
                const sPill = document.getElementById('sPill');
                const sMsg = document.getElementById('sMsg');
                const result = document.getElementById('result');

                if (!url) {
                    alert('សូមបញ្ចូល Link TikTok ជាមុនសិន!');
                    return;
                }

                result.innerHTML = '';
                pFill.style.width = '45%';
                sPill.innerText = 'ស្ថានភាព: កំពុងដំណើរការ...';
                sMsg.style.color = '#38bdf8';
                sMsg.innerText = 'កំពុងទាញទិន្នន័យវីដេអូ / រូបភាព... ⏳';

                try {
                    const res = await fetch('/download', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ url })
                    });
                    const data = await res.json();

                    if (data.success) {
                        pFill.style.width = '100%';
                        sPill.innerText = 'ស្ថានភាព: រួចរាល់';
                        sMsg.style.color = '#34d399';
                        sMsg.innerText = 'ទាញយកជោគជ័យ! ចុចប៊ូតុងខាងក្រោមដើម្បីរក្សាទុក...';

                        let html = '';
                        data.media.forEach((item, idx) => {
                            const label = item.type === 'photo' 
                                ? `🖼️ ទាញយករូបភាពទី ${idx + 1} (HD)` 
                                : `🎬 ទាញយកវីដេអូ (No Watermark HD)`;
                            html += `<a class="save-link" href="${item.url}" target="_blank" download>${label}</a>`;
                        });
                        result.innerHTML = html;
                    } else {
                        pFill.style.width = '0%';
                        sPill.innerText = 'ស្ថានភាព: បរាជ័យ';
                        sMsg.style.color = '#f87171';
                        sMsg.innerText = 'មានបញ្ហា៖ ' + (data.error || 'មិនអាចទាញយកបានទេ');
                    }
                } catch (err) {
                    pFill.style.width = '0%';
                    sPill.innerText = 'ស្ថានភាព: កំហុសប្រព័ន្ធ';
                    sMsg.style.color = '#f87171';
                    sMsg.innerText = 'មិនអាចភ្ជាប់ទៅកាន់ Server បានទេ!';
                }
            }
        </script>
    </body>
    </html>
    '''

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')

    if not url:
        return jsonify({'error': 'សូមបញ្ចូល Link ជាមុនសិន!'}), 400

    try:
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'quiet': True,
            'no_warnings': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # ករណីជា Photo Slideshow (មានរូបភាពច្រើនសន្លឹក)
            if 'entries' in info:
                media_list = []
                for entry in info['entries']:
                    img_url = entry.get('url') or entry.get('display_url')
                    if img_url:
                        media_list.append({'type': 'photo', 'url': img_url})
                return jsonify({'success': True, 'media': media_list})
            
            # ករណីជា Video ធម្មតា
            else:
                video_url = info.get('url')
                if not video_url and 'requested_formats' in info:
                    video_url = info['requested_formats'][0]['url']
                return jsonify({
                    'success': True, 
                    'media': [{'type': 'video', 'url': video_url}]
                })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
