import os
import re
import shutil
import tempfile

from flask import Flask, render_template, request, send_file, flash, redirect, url_for
import yt_dlp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

INSTAGRAM_URL = re.compile(
    r"^https?://(www\\.)?instagram\\.com/(reel|reels|p|tv)/",
    re.I,
)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/download")
def download():
    url = (request.form.get("url") or "").strip()

    if not INSTAGRAM_URL.match(url):
        flash("Esse link não parece ser de um Reel ou publicação do Instagram. Confira e tente novamente.", "error")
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
        "socket_timeout": 25,
        "retries": 2,
    }

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = ydl.prepare_filename(info)

        if not os.path.exists(path):
            candidates = [
                os.path.join(tempdir, name)
                for name in os.listdir(tempdir)
                if os.path.isfile(os.path.join(tempdir, name))
            ]
            path = candidates[0] if candidates else None

        if not path:
            raise RuntimeError("O arquivo não foi encontrado após o download.")

        response = send_file(
            path,
            as_attachment=True,
            download_name=os.path.basename(path),
        )
        response.call_on_close(lambda: shutil.rmtree(tempdir, ignore_errors=True))
        return response

    except Exception as exc:
        app.logger.exception("Falha ao baixar publicação do Instagram: %s", exc)
        shutil.rmtree(tempdir, ignore_errors=True)
        flash(
            "Não foi possível obter esse vídeo. Ele pode ser privado, restrito ou o Instagram pode ter bloqueado o acesso. Tente uma publicação pública.",
            "error",
        )
        return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
