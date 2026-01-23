
FROM python:3.11-slim

WORKDIR /app

# Optional: OCR dependencies (depending on which backend you use).
# If you plan to use Tesseract CLI OCR, install it.
# RUN apt-get update && apt-get install -y tesseract-ocr && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8020
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8020"]