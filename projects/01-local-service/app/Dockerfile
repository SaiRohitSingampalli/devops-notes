# Lab tag for readability. Resolve and maintain a digest before production use.
FROM python:3.12-slim
WORKDIR /app
COPY app.py /app/app.py
ENV BIND=0.0.0.0 PORT=8080 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
EXPOSE 8080
CMD ["python", "-B", "/app/app.py"]
