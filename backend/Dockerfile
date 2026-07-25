FROM python:3.12-slim

WORKDIR /app

# Copy just the requirements file first so Docker can cache this layer.
# Rebuilds only re-run pip install when requirements.txt actually changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
