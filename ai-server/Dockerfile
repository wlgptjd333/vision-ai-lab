FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# [노트와 다름] 노트는 requirements.txt 를 그대로 설치.
# requirements.txt 의 torch 는 CUDA 빌드(nvidia-* 수 GB)라서 컨테이너에는 CPU 빌드를 먼저 설치하고
# torch / nvidia / cuda / triton 줄만 빼고 나머지를 설치한다. (로컬 .venv 는 GPU 그대로)
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.15.0 \
    && grep -viE '^(torch|triton|nvidia-|cuda-)' requirements.txt > requirements-docker.txt \
    && pip install --no-cache-dir -r requirements-docker.txt

COPY . .

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
