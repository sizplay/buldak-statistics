# 🔥 TikTok 불닭 콘텐츠 통계 검색 AI Agent

LangChain, Google Gemini, Supabase를 사용하여 TikTok 불닭 콘텐츠 데이터를 자연어로 검색하고 분석하는 풀스택 AI 애플리케이션입니다.

## 🎯 주요 기능

- 🤖 **자연어 쿼리**: 한국어로 질문하면 자동으로 SQL 쿼리 생성
- 📊 **통계 분석**: 조회수 분포, 성장률, 바이럴 패턴 등 다양한 통계 분석
- 🎬 **콘텐츠 분석**: 포맷, Hook 패턴, 바이럴 테마 등 영상 특성 분석
- 👥 **크리에이터 분석**: 팔로워 티어, 재참여율, 지역 분포 분석
- 🌐 **웹 인터페이스**: Next.js 기반 채팅 UI로 브라우저에서 바로 사용
- 🔍 **스마트 검색**: Gemini AI가 의도를 파악하여 적절한 SQL 쿼리 자동 생성

## 🏗️ 프로젝트 구조

```
langchain-statistics/
├── 백엔드 (Python)
│   ├── config.py           # 환경 변수 및 설정
│   ├── database.py         # Supabase 연결 관리
│   ├── agent.py            # LangChain SQL Agent
│   ├── api.py              # FastAPI 서버
│   ├── main.py             # CLI 인터페이스
│   ├── example.py          # Python 예제
│   ├── import_data.py      # 데이터 import 스크립트
│   ├── schema.sql          # Supabase 스키마
│   └── requirements.txt    # Python 의존성
│
└── 프론트엔드 (Next.js)
    └── web/
        ├── src/
        │   ├── app/              # Next.js App Router
        │   ├── components/       # React 컴포넌트
        │   └── lib/             # API 클라이언트
        ├── package.json
        └── tsconfig.json
```

## 🚀 빠른 시작

### 1. 환경 설정

#### 백엔드 (.env)

```bash
# 루트 디렉토리에 .env 파일 생성
cp .env.example .env
```

`.env` 파일:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
GOOGLE_API_KEY=your-google-api-key
DATABASE_URL=postgresql://postgres:password@db.your-project.supabase.co:5432/postgres
```

#### 프론트엔드 (web/.env.local)

```bash
cd web
cp .env.local.example .env.local
```

`.env.local` 파일:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 2. 백엔드 설치 및 실행

```bash
# Python 의존성 설치
pip install -r requirements.txt

# Supabase 테이블 생성 (Supabase 대시보드 SQL Editor에서 실행)
# schema.sql 파일 내용 복사/붙여넣기

# 데이터 import (선택사항)
python import_data.py data/tiktok_videos.json

# FastAPI 서버 실행
python api.py
# 또는
uvicorn api:app --reload
```

서버가 http://localhost:8000 에서 실행됩니다.

### 3. 프론트엔드 설치 및 실행

```bash
cd web

# 의존성 설치
npm install
# 또는
yarn install

# 개발 서버 실행
npm run dev
# 또는
yarn dev
```

브라우저에서 http://localhost:3000 을 열면 웹 인터페이스가 표시됩니다.

## 💻 사용 방법

### 방법 1: 웹 인터페이스 (추천)

1. 백엔드 서버 실행: `python api.py`
2. 프론트엔드 실행: `cd web && npm run dev`
3. 브라우저에서 http://localhost:3000 접속
4. 채팅 인터페이스에 질문 입력

### 방법 2: CLI (터미널)

```bash
python main.py
```

### 방법 3: Python 스크립트

```python
from agent import CustomStatisticsAgent

agent = CustomStatisticsAgent()
result = agent.query("조회수 상위 1% 영상의 공통 포맷은?")
print(result["answer"])
```

### 방법 4: API 직접 호출

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "전체 영상 개수는?"}'
```

## 📊 예제 질문

### 기본 통계
- 전체 영상 개수는?
- 평균 조회수와 중간값 조회수는?
- 불닭 콘텐츠의 조회수 중간값과 평균값의 차이는?

### 조회수 분포
- 전체 영상 중 10만/50만/100만/1000만 조회수 비중은?
- 바이럴이 터지기 쉬운 조회수 밴드별 분포는?
- 조회수 1M 이상인 영상은 전체의 몇 %?

### 시계열 분석
- 월별 조회수 성장률 추이는?
- 바이럴 딥 스팟(특정 시기 급증)은 언제?
- 최근 3개월간 월별 평균 조회수는?

### 포맷 및 콘텐츠 분석
- 조회수 상위 1% 영상에서 공통적으로 사용된 포맷 유형은?
- video_format_type별 평균 조회수와 바이럴 비율은?
- 가장 성과가 좋은 Hook 패턴은?

### 지역별 분석
- 주요 국가별 분포는?
- 지역별 평균 조회수가 가장 높은 국가는?
- 각 지역별 바이럴 영상 비율은?

### 크리에이터 분석
- 나노·마이크로 크리에이터(1k~50k) 비중은?
- 조회수 상위 1%의 크리에이터 팔로워 수 분포는?
- 불닭 관련 영상을 3회 이상 올린 재참여율은?

## 🛠️ 기술 스택

### 백엔드
- **Python 3.8+**
- **LangChain** - AI Agent 프레임워크
- **Google Gemini** - LLM (gemini-1.5-pro)
- **FastAPI** - REST API 서버
- **Supabase** - PostgreSQL 데이터베이스
- **SQLAlchemy** - SQL ORM

### 프론트엔드
- **Next.js 15** - React 프레임워크
- **React 19** - UI 라이브러리
- **TypeScript** - 타입 안전성
- **Tailwind CSS** - 스타일링
- **Axios** - HTTP 클라이언트

## 📁 데이터 스키마

### 주요 테이블: `tiktok_videos`

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | BIGINT | 영상 고유 ID |
| influencer | TEXT | 크리에이터 이름 |
| subscribers | INTEGER | 구독자 수 |
| region | VARCHAR | 지역/국가 |
| views | BIGINT | 조회수 |
| likes | INTEGER | 좋아요 수 |
| comments | INTEGER | 댓글 수 |
| engagement_rate | DECIMAL | 인게이지먼트율 |
| video_format_type | VARCHAR | 영상 포맷 (Tutorial, Review 등) |
| hook_pattern | VARCHAR | Hook 패턴 |
| virality_theme | VARCHAR | 바이럴 테마 |
| brand_mention_presence | BOOLEAN | 브랜드 언급 여부 |
| content_date | DATE | 콘텐츠 날짜 |

## 🔧 API 엔드포인트

### `POST /query`
자연어 질문으로 통계 조회

```json
{
  "question": "전체 영상 개수는?"
}
```

### `GET /health`
서버 상태 확인

### `GET /stats/overview`
전체 통계 개요

### `GET /examples`
예제 질문 목록

### `GET /tables`
사용 가능한 테이블 목록

## 📖 문서

- API 문서: http://localhost:8000/docs (FastAPI Swagger UI)
- Interactive API: http://localhost:8000/redoc

## 🐛 문제 해결

### 백엔드 연결 오류
- `.env` 파일이 올바르게 설정되었는지 확인
- Supabase 프로젝트가 활성 상태인지 확인
- `DATABASE_URL`이 정확한지 확인

### 프론트엔드 연결 오류
- 백엔드 서버가 실행 중인지 확인 (http://localhost:8000)
- `web/.env.local`의 `NEXT_PUBLIC_API_URL`이 올바른지 확인
- CORS 오류 시 `api.py`의 `allow_origins` 확인

### API 키 오류
- Google Gemini API 키가 유효한지 확인
- API 할당량이 남아있는지 확인

## 📝 라이선스

MIT License

## 🤝 기여

이슈와 PR은 언제나 환영합니다!
