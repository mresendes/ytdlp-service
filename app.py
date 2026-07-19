import glob
import io
import os
import tempfile

from flask import Flask, jsonify, request, send_file
import yt_dlp

app = Flask(__name__)


@app.route("/extract-audio", methods=["POST"])
def extract_audio():
    data = request.get_json(force=True, silent=True) or {}
    url = data.get("url")
    if not url:
        return jsonify({"error": "campo 'url' em falta no corpo do pedido"}), 400

    with tempfile.TemporaryDirectory() as tmpdir:
        output_template = os.path.join(tmpdir, "%(id)s.%(ext)s")
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_template,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "0",
                }
            ],
            "quiet": True,
            "no_warnings": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
        except Exception as exc:  # erros de extração do yt-dlp (site não suportado, vídeo indisponível, etc.)
            return jsonify({"error": str(exc)}), 500

        mp3_files = glob.glob(os.path.join(tmpdir, "*.mp3"))
        if not mp3_files:
            return jsonify({"error": "não foi possível extrair áudio deste URL"}), 500

        # Lê para memória antes do TemporaryDirectory ser apagado ao sair do 'with'
        with open(mp3_files[0], "rb") as f:
            audio_bytes = f.read()

    buffer = io.BytesIO(audio_bytes)
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="audio/mpeg",
        as_attachment=True,
        download_name="audio.mp3",
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, threaded=True)
