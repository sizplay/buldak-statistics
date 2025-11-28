#!/bin/bash
# Google Cloud Run 배포 스크립트

set -e

# 설정
PROJECT_ID="${GCP_PROJECT_ID:-your-gcp-project-id}"
REGION="asia-northeast3"
SERVICE_NAME="buldak-stats-api"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "======================================"
echo "  Google Cloud Run 배포 스크립트"
echo "======================================"
echo ""
echo "Project ID: ${PROJECT_ID}"
echo "Region: ${REGION}"
echo "Service: ${SERVICE_NAME}"
echo ""

# 1. Docker 이미지 빌드
echo "1. Docker 이미지 빌드 중..."
docker build -t ${IMAGE_NAME}:latest .

# 2. Container Registry에 푸시
echo "2. Container Registry에 푸시 중..."
docker push ${IMAGE_NAME}:latest

# 3. Cloud Run에 배포
echo "3. Cloud Run에 배포 중..."
gcloud run deploy ${SERVICE_NAME} \
  --image ${IMAGE_NAME}:latest \
  --region ${REGION} \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars "SUPABASE_URL=${SUPABASE_URL}" \
  --set-env-vars "SUPABASE_ANON_KEY=${SUPABASE_ANON_KEY}" \
  --set-env-vars "GOOGLE_API_KEY=${GOOGLE_API_KEY}" \
  --memory 512Mi \
  --cpu 1 \
  --timeout 60s \
  --concurrency 80

echo ""
echo "======================================"
echo "  배포 완료!"
echo "======================================"

# 배포된 URL 확인
gcloud run services describe ${SERVICE_NAME} --region ${REGION} --format 'value(status.url)'
