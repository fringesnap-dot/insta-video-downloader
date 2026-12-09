import os
import re
import tempfile
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
import yt_dlp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

INSTAGRAM_URL = re.compile(r"^https?://(www\\.)?instagram\\.com/(reel|reels|p|tv)/", re.I)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/download")
def download():
    url = (request.form.get("url") or "").strip()
    if not INSTAGRAM_URL.match(url):
        flash("Cole um link válido de publicação ou Reel público do Instagram.")
        return redirect(url_for("index"))

    tempdir = tempfile.mkdtemp(prefix="igdl_")
    output = os.path.join(tempdir, "video.%(ext)s")
    opts = {
        "outtmpl": output,
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
        "max_filesize": 250 * 1024 * 1024,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = ydl.prepare_filename(info)
        if not os.path.exists(path):
            candidates = [os.path.join(tempdir, f) for f in os.listdir(tempdir)]
            path = next((p for p in candidates if os.path.isfile(p)), None)
        if not path:
            raise RuntimeError("O arquivo não foi encontrado após o download.")
        return send_file(path, as_attachment=True, download_name=os.path.basename(path))
    except Exception:
        flash("Não foi possível baixar esse vídeo. O Instagram pode bloquear o acesso, ou a publicação pode ser privada/restrita. Tente um link público.")
        return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
