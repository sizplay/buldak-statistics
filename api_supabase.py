"""
Supabase용 FastAPI 백엔드
Supabase REST API + LangChain을 사용한 자연어 통계 검색 API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
import httpx
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from database import db

# .env 파일 경로 명시적 지정
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Supabase 설정
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")

# FastAPI 앱 초기화
app = FastAPI(
    title="TikTok 불닭 통계 검색 API (Supabase)",
    description="Supabase REST API를 사용한 실제 데이터 API",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# LLM 인스턴스
llm = None


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class QueryRequest(BaseModel):
    question: str
    mode: Optional[str] = "sql"
    conversation_history: Optional[List[ChatMessage]] = None  # 이전 대화 내용


class QueryResponse(BaseModel):
    success: bool
    question: str
    answer: Optional[str] = None
    error: Optional[str] = None
    query_type: Optional[str] = None
    sql_query: Optional[str] = None  # 실행된 SQL 쿼리
    thinking: Optional[str] = None  # 사고 과정
    chartData: Optional[Dict] = None  # 차트 데이터


def get_supabase_headers():
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Prefer": "count=exact"
    }


async def fetch_supabase_data(select: str = "*", filters: str = "", limit: int = 1000) -> dict:
    """Supabase에서 데이터 조회"""
    url = f"{SUPABASE_URL}/rest/v1/buldak?select={select}"
    if filters:
        url += f"&{filters}"
    if limit:
        url += f"&limit={limit}"

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=get_supabase_headers())
        count = response.headers.get("content-range", "0/0").split("/")[-1]
        return {
            "data": response.json(),
            "total_count": int(count) if count.isdigit() else len(response.json())
        }


async def execute_supabase_query(query_type: str, params: dict) -> dict:
    """Supabase REST API를 통한 동적 쿼리 실행"""
    try:
        select = params.get("select", "id")
        filters = params.get("filters", "")
        limit = params.get("limit", 0)

        result = await fetch_supabase_data(select=select, filters=filters, limit=limit)
        return {
            "success": True,
            "count": result["total_count"],
            "data": result["data"][:10] if result["data"] else []  # 최대 10개만 반환
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_statistics() -> dict:
    """통계 데이터 수집"""
    stats = {}

    # 전체 개수
    result = await fetch_supabase_data(select="id", limit=0)
    stats["total_videos"] = result["total_count"]

    # 조회수/좋아요 통계
    result = await fetch_supabase_data(select="views,likes,comments,subscribers")
    data = result["data"]
    views = [d.get("views", 0) or 0 for d in data]
    likes = [d.get("likes", 0) or 0 for d in data]

    stats["total_views"] = sum(views)
    stats["avg_views"] = stats["total_views"] / len(views) if views else 0
    stats["max_views"] = max(views) if views else 0
    stats["total_likes"] = sum(likes)

    # 지역별 통계
    result = await fetch_supabase_data(select="region,views")
    region_stats = {}
    for row in result["data"]:
        region = row.get("region") or "Unknown"
        if region not in region_stats:
            region_stats[region] = {"count": 0, "views": 0}
        region_stats[region]["count"] += 1
        region_stats[region]["views"] += row.get("views", 0) or 0
    stats["by_region"] = dict(sorted(region_stats.items(), key=lambda x: x[1]["count"], reverse=True)[:10])

    # 포맷별 통계
    result = await fetch_supabase_data(select="video_format_type,views")
    format_stats = {}
    for row in result["data"]:
        fmt = row.get("video_format_type") or "Unknown"
        if fmt not in format_stats:
            format_stats[fmt] = {"count": 0, "views": 0}
        format_stats[fmt]["count"] += 1
        format_stats[fmt]["views"] += row.get("views", 0) or 0
    stats["by_format"] = dict(sorted(format_stats.items(), key=lambda x: x[1]["count"], reverse=True))

    # 바이럴 테마별 통계
    result = await fetch_supabase_data(select="virality_theme,views")
    theme_stats = {}
    for row in result["data"]:
        theme = row.get("virality_theme") or "Unknown"
        if theme not in theme_stats:
            theme_stats[theme] = {"count": 0, "views": 0}
        theme_stats[theme]["count"] += 1
        theme_stats[theme]["views"] += row.get("views", 0) or 0
    stats["by_theme"] = dict(sorted(theme_stats.items(), key=lambda x: x[1]["count"], reverse=True))

    # 조회수 100만 이상
    result = await fetch_supabase_data(select="id", filters="views=gte.1000000", limit=0)
    stats["videos_over_1m"] = result["total_count"]

    # Top 10 영상
    result = await fetch_supabase_data(
        select="influencer,views,likes,region,video_format_type",
        filters="order=views.desc",
        limit=10
    )
    stats["top_10_by_views"] = result["data"]

    # rag_summary_narrative 필드 통계
    result = await fetch_supabase_data(select="id", filters="rag_summary_narrative=neq.null", limit=0)
    stats["videos_with_rag_summary"] = result["total_count"]

    # 주요 필드별 NULL 아닌 개수
    field_counts = {}
    for field in ["rag_summary_narrative", "video_format_type", "virality_theme", "hook_pattern", "cooking_method", "core_motivation"]:
        result = await fetch_supabase_data(select="id", filters=f"{field}=neq.null", limit=0)
        field_counts[field] = result["total_count"]
    stats["field_not_null_counts"] = field_counts

    return stats


# 런타임 스키마 캐시
table_schema_cache: Dict = {}

async def load_table_schema():
    """런타임에 테이블 스키마 로드"""
    global table_schema_cache
    try:
        # 샘플 데이터에서 컬럼 목록 추출
        result = await fetch_supabase_data(select="*", limit=1)
        if result["data"]:
            columns = list(result["data"][0].keys())
            table_schema_cache = {
                "table_name": "buldak",
                "columns": columns,
                "column_count": len(columns)
            }
            print(f"✅ 스키마 로드 완료: {len(columns)}개 컬럼")
            return columns
    except Exception as e:
        print(f"⚠️ 스키마 로드 실패: {e}")
    return []

def get_schema_prompt() -> str:
    """스키마 정보를 프롬프트용 문자열로 변환"""
    if not table_schema_cache.get("columns"):
        return "- 테이블명: buldak (스키마 정보 로드 중)"

    columns = table_schema_cache["columns"]
    return f"""- 테이블명: buldak
- 전체 컬럼 ({len(columns)}개): {', '.join(columns)}"""

@app.on_event("startup")
async def startup_event():
    """앱 시작시 LLM 및 스키마 초기화"""
    global llm
    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY 환경변수가 필요합니다")

        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError("SUPABASE_URL과 SUPABASE_ANON_KEY 환경변수가 필요합니다")

        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0,
            convert_system_message_to_human=True
        )

        # 런타임에 스키마 로드
        await load_table_schema()

        print("✅ Supabase API 서버 초기화 완료!")
        print(f"📂 Supabase URL: {SUPABASE_URL}")

    except Exception as e:
        print(f"❌ 초기화 실패: {e}")
        import traceback
        traceback.print_exc()


@app.get("/")
async def root():
    return {
        "message": "TikTok 불닭 통계 API (Supabase)",
        "status": "running",
        "database": "Supabase PostgreSQL"
    }


@app.post("/query", response_model=QueryResponse)
async def query_statistics(request: QueryRequest):
    """자연어 질문으로 통계 조회"""
    if not llm:
        raise HTTPException(status_code=500, detail="LLM이 초기화되지 않았습니다")

    try:
        # 통계 데이터 수집
        stats = await get_statistics()

        # 런타임 스키마 정보 가져오기
        schema_info = get_schema_prompt()

        # LLM에게 질문과 데이터 전달
        system_prompt = f"""당신은 TikTok 불닭 콘텐츠 통계 분석 전문가입니다.
주어진 통계 데이터를 기반으로 사용자의 질문에 정확하게 답변합니다.

## 중요: 주어진 데이터에서 답변을 찾으세요!
통계 데이터에는 이미 계산된 다양한 정보가 포함되어 있습니다:
- total_videos: 전체 영상 수
- total_views: 총 조회수
- avg_views: 평균 조회수
- by_region: 지역별 통계
- by_format: 포맷별 통계
- by_theme: 바이럴 테마별 통계
- videos_over_1m: 100만 조회수 이상 영상 수
- videos_with_rag_summary: rag_summary_narrative가 있는 영상 수
- field_not_null_counts: 주요 필드별 NULL이 아닌 개수
  * rag_summary_narrative, video_format_type, virality_theme, hook_pattern 등

**반드시 주어진 데이터에서 답변을 찾아 제공하세요. 데이터가 있으면 정확한 숫자를 답변하세요.**

## ⚠️ 중요: 이전 대화 맥락 참조
- 사용자가 "그거", "그것", "위에서", "아까", "방금" 등의 지시어를 사용하면 이전 대화를 참조하세요
- 예: 이전 질문이 "rag_summary_narrative가 있는 개수"였고, 현재 질문이 "그거 국가별로"라면:
  → rag_summary_narrative IS NOT NULL인 데이터를 국가별로 분석해야 합니다
- SQL 쿼리에서도 이전 맥락의 필터 조건(WHERE절)을 유지해야 합니다

## 응답 형식 (반드시 지켜주세요)
응답은 반드시 다음 JSON 형식으로 작성하세요:
```json
{{
  "thinking": "질문을 분석하고 어떤 데이터에서 답을 찾을지 설명 (한국어, 2-3문장)",
  "sql": "해당 질문을 처리하기 위한 PostgreSQL 쿼리 (참고용)",
  "answer": "사용자에게 보여줄 답변 (마크다운 형식, 정확한 숫자 포함)",
  "chartData": {{
    "type": "bar 또는 pie",
    "title": "차트 제목",
    "data": [{{"name": "항목명", "value": 숫자}}, ...]
  }}
}}
```

## 차트 데이터 작성 지침
- 분포, 비교, 순위 질문에는 반드시 chartData를 포함하세요
- 단순 숫자 하나만 답하는 경우(예: "전체 개수는?")는 chartData 생략
- 차트 타입:
  * bar: 개수 비교, 순위, 시계열 (예: 지역별 영상 수, Top 10)
  * pie: 비율, 분포 (예: 포맷별 비중)
- data 배열: [{{"name": "카테고리명", "value": 숫자}}, ...] 형식 필수

## Thinking 작성 지침
- 질문의 핵심을 파악
- 주어진 데이터의 어떤 필드에서 답을 찾을 수 있는지 설명
- 자연스러운 한국어로 작성

## SQL 작성 지침 (참고용)
{schema_info}

## 답변 작성 지침
1. **주어진 데이터에서 정확한 숫자를 찾아 답변하세요**
2. 한국어로 명확하게 답변합니다
3. 숫자는 포맷팅하여 보기 좋게 표시합니다 (예: 1,234,567)
4. 비율은 퍼센트로 표시합니다 (예: 12.5%)
5. 중요한 숫자는 **굵게** 표시합니다
6. 목록이 필요한 경우 번호를 매깁니다
6. 간결하고 핵심적인 답변을 제공합니다
"""

        # 이전 대화 히스토리 구성
        conversation_context = ""
        previous_topic = ""
        if request.conversation_history and len(request.conversation_history) > 0:
            recent_history = request.conversation_history[-6:]  # 최근 6개 메시지만 사용
            history_parts = []
            for msg in recent_history:
                role_label = "사용자" if msg.role == "user" else "AI"
                history_parts.append(f"{role_label}: {msg.content[:300]}")  # 각 메시지 300자 제한
            conversation_context = "\n".join(history_parts)

            # 이전 질문에서 주제 추출 (가장 최근 사용자 질문)
            for msg in reversed(recent_history):
                if msg.role == "user" and msg.content != request.question:
                    previous_topic = msg.content
                    break

        if conversation_context:
            user_message = f"""## 🔴 중요: 이전 대화 맥락 (반드시 참조!)
{conversation_context}

## 현재 질문: {request.question}

⚠️ 만약 현재 질문에 "그거", "이거", "그것", "위", "아까", "방금", "not null인거" 등 지시어가 있다면:
- 이전 대화에서 언급된 조건(예: rag_summary_narrative IS NOT NULL)을 현재 질문에도 적용하세요
- 이전 질문: "{previous_topic}"의 맥락을 유지하세요

통계 데이터:
{json.dumps(stats, ensure_ascii=False, indent=2)}

위 데이터를 기반으로 JSON 형식으로 답변해주세요."""
        else:
            user_message = f"""질문: {request.question}

통계 데이터:
{json.dumps(stats, ensure_ascii=False, indent=2)}

위 데이터를 기반으로 JSON 형식으로 답변해주세요."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ]

        response = llm.invoke(messages)

        # JSON 응답 파싱
        response_text = response.content
        sql_query = None
        thinking = None
        answer = response_text
        chart_data = None

        try:
            # JSON 블록 추출
            import re
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                parsed = json.loads(json_str)
                thinking = parsed.get("thinking")
                sql_query = parsed.get("sql")
                answer = parsed.get("answer", response_text)
                chart_data = parsed.get("chartData")
            else:
                # JSON 블록 없이 직접 JSON인 경우
                parsed = json.loads(response_text)
                thinking = parsed.get("thinking")
                sql_query = parsed.get("sql")
                answer = parsed.get("answer", response_text)
                chart_data = parsed.get("chartData")
        except:
            # JSON 파싱 실패시 원본 사용
            pass

        return QueryResponse(
            success=True,
            question=request.question,
            answer=answer,
            query_type="supabase",
            sql_query=sql_query,
            thinking=thinking,
            chartData=chart_data
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return QueryResponse(
            success=False,
            question=request.question,
            error=str(e)
        )


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {
        "status": "healthy",
        "llm_initialized": llm is not None,
        "database_connected": True,
        "database_type": "Supabase PostgreSQL"
    }


@app.get("/stats/overview")
async def get_stats_overview():
    """통계 개요"""
    try:
        # 전체 개수
        result = await fetch_supabase_data(select="id", limit=0)
        total_videos = result["total_count"]

        # 조회수 통계
        result = await fetch_supabase_data(select="views,influencer")
        data = result["data"]
        views = [d.get("views", 0) or 0 for d in data]
        total_views = sum(views)
        avg_views = total_views / len(views) if views else 0
        total_creators = len(set(d.get("influencer") for d in data if d.get("influencer")))

        return {
            "total_videos": total_videos,
            "total_views": int(total_views),
            "avg_views": round(avg_views, 2),
            "total_creators": total_creators
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/schema/{table_name}")
async def get_table_schema(table_name: str):
    """테이블 스키마 조회"""
    try:
        table_info = db.get_table_info(table_name)

        # 컬럼 정보를 더 읽기 쉽게 변환
        columns = []
        for col in table_info["columns"]:
            columns.append({
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col.get("nullable", True),
                "default": str(col.get("default", "")) if col.get("default") else None
            })

        return {
            "table_name": table_name,
            "primary_key": table_info["primary_key"].get("constrained_columns", []) if table_info["primary_key"] else [],
            "columns": columns,
            "total_columns": len(columns)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/schema/{table_name}/sample")
async def get_table_sample(table_name: str, limit: int = 5):
    """테이블 샘플 데이터 조회"""
    try:
        # Supabase에서 샘플 데이터 가져오기
        result = await fetch_supabase_data(select="*", limit=limit)

        if not result["data"]:
            return {
                "table_name": table_name,
                "sample_count": 0,
                "sample_data": [],
                "columns": []
            }

        # 첫 번째 행의 키를 컬럼명으로 사용
        columns = list(result["data"][0].keys()) if result["data"] else []

        return {
            "table_name": table_name,
            "sample_count": len(result["data"]),
            "columns": columns,
            "sample_data": result["data"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tables")
async def get_tables():
    """사용 가능한 테이블 목록 조회"""
    try:
        tables = db.get_table_names()
        return {
            "tables": tables,
            "total": len(tables)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/examples")
async def get_example_questions():
    """예제 질문 목록"""
    return {
        "basic": [
            "전체 영상 개수는?",
            "평균 조회수는?",
            "총 조회수는?",
            "총 좋아요 수는?",
            "총 크리에이터 수는?"
        ],
        "distribution": [
            "조회수 100만 이상인 영상은 몇 개?",
            "조회수 Top 10 영상은?",
            "좋아요 Top 10 영상은?",
            "가장 조회수가 높은 영상은?",
            "조회수 50만 이상 100만 미만 영상은?"
        ],
        "region": [
            "지역별 영상 개수는?",
            "필리핀 영상은 몇 개?",
            "미국 영상의 평균 조회수는?",
            "어느 지역이 가장 많아?",
            "지역별 평균 조회수 비교"
        ],
        "format": [
            "영상 포맷별 분포는?",
            "바이럴 테마별 분포는?",
            "훅 패턴별 분포는?",
            "가장 인기있는 포맷은?",
            "Tutorial 포맷의 총 조회수는?"
        ],
        "creator": [
            "가장 활발한 크리에이터 Top 10은?",
            "크리에이터별 평균 조회수 Top 10은?",
            "영상 10개 이상 올린 크리에이터는?",
            "구독자 10만 이상 크리에이터는 몇 명?"
        ],
        "trend": [
            "Hack 테마 영상의 평균 조회수는?",
            "어떤 훅 패턴이 가장 효과적이야?",
            "Challenge 포맷 vs Meme 포맷 비교",
            "가장 engagement가 높은 지역은?"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
