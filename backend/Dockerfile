# Build từ thư mục gốc repo để copy được shared/:
#   docker build -f backend/Dockerfile .
# Hugging Face Spaces (Docker SDK) lắng nghe cổng 7860.
FROM python:3.11-slim

WORKDIR /app
COPY backend/pyproject.toml ./
COPY backend/app ./app
RUN pip install --no-cache-dir .
COPY shared /shared
ENV M26_CONSTANTS_PATH=/shared/constants.json

EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
