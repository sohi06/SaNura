FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# NOTE: models/cnn_best.keras (118 MB) is NOT in GitHub — it must be
# present in backend/models/ in the build context (or mounted at
# runtime), otherwise /predict returns 503. Set SMTP_* env vars for
# real verification emails and SANURA_DB_PATH to a persistent disk
# (see backend/.env.example and the root README "Hosting" section).

# Hugging Face Spaces expects port 7860; Render/Railway set $PORT.
# Locally: docker run -p 8000:8000 sanura-backend
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
