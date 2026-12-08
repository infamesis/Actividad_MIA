FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY foro_global.py .
ENTRYPOINT ["python", "foro_global.py"]
