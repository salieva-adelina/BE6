FROM python:3.12-slim
WORKDIR /worker
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
COPY requirements.txt /worker/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY worker /worker/worker
CMD ["python", "-m", "worker.main"]
