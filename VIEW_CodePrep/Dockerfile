FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc g++ libc6-dev default-jdk-headless \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . /app
ENV VCP_DB=/app/data/codeprep.db
EXPOSE 8080
CMD ["python3", "server.py", "--port", "8080"]
