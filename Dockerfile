FROM python:3.11-slim
WORKDIR /app
COPY data.txt .
COPY procesar.py .
COPY app/ ./app/
CMD ["python", "procesar.py"]
