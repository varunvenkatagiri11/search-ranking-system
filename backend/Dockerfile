FROM python:3.11-slim

WORKDIR /app

# libgomp1 provides the OpenMP runtime lightgbm's compiled extension
# needs at import time — without it the process crashes on startup.
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy just the requirements file first so Docker can cache this layer.
# Rebuilds only re-run pip install when requirements.txt actually changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
