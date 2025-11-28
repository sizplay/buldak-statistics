# Python FastAPI Backend Dockerfile for Google Cloud Run
FROM python:3.11-slim

WORKDIR /app

# 시스템 의존성 설치
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python 의존성 복사 및 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 앱 코드 복사 (.env는 Cloud Run 환경변수로 설정)
COPY api_supabase.py .

# 포트 노출 (Cloud Run은 8080 사용)
EXPOSE 8080

# Cloud Run은 PORT 환경변수로 포트 지정
ENV PORT=8080

# 서버 실행
CMD ["python", "api_supabase.py"]
