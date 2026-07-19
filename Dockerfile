FROM python:3.12-alpine

# ffmpeg é necessário aqui porque o yt-dlp o invoca como subprocesso local
# para extrair/converter o áudio — não pode ser partilhado de outro container.
RUN apk add --no-cache ffmpeg

RUN pip install --no-cache-dir --break-system-packages yt-dlp flask

WORKDIR /app
COPY app.py .

EXPOSE 8000
CMD ["python", "app.py"]
