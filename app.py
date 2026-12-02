import os
from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

# ធ្វើជា Website ផ្ទាល់តែមួយ file តែម្ដង មិនបាច់ពឹងផ្អែកលើ index.html
@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html lang="km">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Alex TikTok Downloader</title>
        <style>
            body { font-family: sans-serif; background: #0f172a; color: #fff; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .container { background: #1e293b; padding: 30px; border-radius: 12px; width: 100%; max-width: 400px; text-align: center; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }
            h2 { color: #38bdf8; margin-bottom: 20px; }
            input { width: 100%; padding: 12px; margin: 10px 0; border-radius: 8px; border: none; background: #334155; color: #fff; box-sizing: border-box; font-size: 16px; }
            button { background: #0ea5e9; color: white; border: none; padding: 12px; width: 100%; border-radius: 8px; cursor: pointer; font-weight: bold; font-size: 16px; }
            button:hover { background: #0284c7; }
            a.btn { display: block; margin-top: 15px; background: #22c55e; color: white; padding: 12px; border-radius: 8px; text-decoration: none; font-weight: bold; }
            .result { margin-top: 15px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>TikTok Downloader</h2>
            <input type="text" id="url" placeholder="ដាក់ Link ទីនេះ...">
            <button onclick="downloadVideo()">Download</button>
            <div id="result" class="result"></div>
        </div>
        <script>
            async function downloadVideo() {
                const url = document.getElementById('url').value;
                const result = document.getElementById('result');
                if(!url) { alert('សូមដាក់ Link ជាមុនសិន!'); return; }
                
                result.innerHTML = 'កំពុងទាញយក... ⏳';
                try {
                    const res = await fetch('/download', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({url})
                    });
                    const data = await res.json();
                    if(data.success) {
                        result.innerHTML = `<a class="btn" href="${data.url}" target="_blank">ចុចទីនេះដើម្បីទាញយកវីដេអូ</a>`;
                    } else {
                        result.innerHTML = '<span style="color:red;">មានកំហុសក្នុងការទាញយក!</span>';
                    }
                } catch (err) {
                    result.innerHTML = '<span style="color:red;">កំហុសប្រព័ន្ធ!</span>';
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
            'format': 'best',
            'quiet': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            video_url = info.get('url')
            return jsonify({'success': True, 'url': video_url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
