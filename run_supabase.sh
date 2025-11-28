#!/bin/bash
# Supabase API 서버 실행 스크립트

cd "$(dirname "$0")"

# venv 활성화
source venv/bin/activate

# 기존 8000 포트 프로세스 종료
lsof -ti:8000 | xargs kill -9 2>/dev/null

echo "🚀 Supabase API 서버 시작..."
python3 api_supabase.py
