from flask import Flask, request, jsonify, send_file, redirect
import yt_dlp
import urllib.parse
import os

app = Flask(__name__)

@app.route("/")
def index():
        return send_file("index.html")
def search_soundcloud(query):
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": True,
        "extract_flat": True
    }
    results = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"scsearch15:{query}", download=False)
        entries = info.get("entries", []) if info else []

        for entry in entries:
            if not entry:
                continue
            vid = str(entry.get("id", ""))
            title = entry.get("title", "Без названия")
            artist = entry.get("uploader", "SoundCloud")

            cover = entry.get("thumbnail") or ""
            if not cover and entry.get("thumbnails"):
                cover = entry["thumbnails"][-1].get("url", "")
            if cover:
                cover = cover.replace("-large.", "-t500x500.")

            # Передаем название и автора для точного получения потока
            q_str = urllib.parse.quote(f"{artist} - {title}", safe="")
            results.append({
                "id": "sc_" + vid,
                "title": title,
                "artist": artist,
                "url": "/api/stream?q=" + q_str,
                "cover": cover
            })
    return results

@app.route("/api/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify([])
    try:
        data = search_soundcloud(query)
        print(f"Найдено по запросу '{query}': {len(data)} шт.")
        return jsonify(data)
    except Exception as e:
        print("Ошибка поиска:", e)
        return jsonify({"error": str(e)}), 500

@app.route("/api/stream")
def stream():
    q = request.args.get("q", "")
    if not q:
        return "No query", 400
    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": True,
        "no_warnings": True
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"scsearch1:{q}", download=False)
            entry = info["entries"][0] if "entries" in info else info
            audio_url = entry["url"]
        return redirect(audio_url, code=302)
    except Exception as e:
        print("Ошибка потока:", e)
        return str(e), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"VICE CITY FM SERVER: http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
