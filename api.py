"""
FastAPI 백엔드 - LangChain Agent를 API로 노출
SQL + Vector 하이브리드 검색 지원
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from agent import CustomStatisticsAgent
from hybrid_agent import HybridStatisticsAgent, QueryType
from vector_agent import VectorSearchAgent
from database import db

# FastAPI 앱 초기화
app = FastAPI(
    title="TikTok 불닭 통계 검색 API",
    description="LangChain + Gemini를 사용한 자연어 통계 검색 API",
    version="1.0.0"
)

# CORS 설정 (Next.js에서 접근 가능하도록)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Next.js 기본 포트
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Agent 전역 인스턴스 (앱 시작시 한번만 초기화)
agent: Optional[CustomStatisticsAgent] = None
hybrid_agent: Optional[HybridStatisticsAgent] = None
vector_agent: Optional[VectorSearchAgent] = None


class QueryRequest(BaseModel):
    """쿼리 요청 모델"""
    question: str
    mode: Optional[str] = "auto"  # auto, sql, vector, hybrid


class VectorSearchRequest(BaseModel):
    """벡터 검색 요청 모델"""
    query: str
    k: Optional[int] = 10
    min_views: Optional[int] = None
    region: Optional[str] = None
    format_type: Optional[str] = None


class VectorSearchResponse(BaseModel):
    """벡터 검색 응답 모델"""
    success: bool
    query: str
    query_type: str
    count: int
    results: List[Dict[str, Any]]
    summary: Optional[str] = None


class QueryResponse(BaseModel):
    """쿼리 응답 모델"""
    success: bool
    question: str
    answer: Optional[str] = None
    error: Optional[str] = None
    query_type: Optional[str] = None  # sql, vector, hybrid
    intermediate_steps: Optional[List[Any]] = None
    related_content: Optional[List[Dict[str, Any]]] = None  # 벡터 검색 결과


class TableInfo(BaseModel):
    """테이블 정보 모델"""
    name: str
    schema: Optional[str] = None


class StatsResponse(BaseModel):
    """통계 응답 모델"""
    total_videos: int
    total_views: int
    avg_views: float
    total_creators: int


@app.on_event("startup")
async def startup_event():
    """앱 시작시 Agent 초기화"""
    global agent, hybrid_agent, vector_agent
    try:
        # 기존 SQL Agent
        agent = CustomStatisticsAgent(model_name="gemini-1.5-pro")
        print("✅ SQL Agent 초기화 완료!")

        # 하이브리드 Agent (SQL + Vector)
        # TODO: 벡터 DB 설정 완료 후 활성화
        # hybrid_agent = HybridStatisticsAgent()
        # print("✅ Hybrid Agent 초기화 완료!")

        # 벡터 검색 Agent
        # TODO: 벡터 DB 설정 완료 후 활성화
        # vector_agent = VectorSearchAgent()
        # print("✅ Vector Agent 초기화 완료!")

    except Exception as e:
        print(f"❌ Agent 초기화 실패: {e}")


@app.get("/")
async def root():
    """API 루트"""
    return {
        "message": "TikTok 불닭 통계 검색 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    try:
        # 데이터베이스 연결 확인
        tables = db.get_table_names()
        return {
            "status": "healthy",
            "agent_initialized": agent is not None,
            "database_connected": len(tables) > 0,
            "tables_count": len(tables)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query", response_model=QueryResponse)
async def query_statistics(request: QueryRequest):
    """
    자연어 질문으로 통계 조회 (모드 선택 가능)

    Args:
        request: 질문이 포함된 요청
            - mode: "auto" (기본), "sql", "vector", "hybrid"

    Returns:
        쿼리 결과
    """
    try:
        # 모드별 처리
        if request.mode == "hybrid" and hybrid_agent:
            result = hybrid_agent.query(request.question)
        elif request.mode == "vector" and vector_agent:
            result = vector_agent.search_similar_videos(query=request.question)
            result["answer"] = result.get("summary", "")
        elif request.mode == "auto" and hybrid_agent:
            # 자동 모드: 하이브리드 에이전트가 판단
            result = hybrid_agent.query(request.question)
        else:
            # 기본: SQL Agent
            if not agent:
                raise HTTPException(status_code=500, detail="Agent가 초기화되지 않았습니다")
            result = agent.query(request.question)
            result["query_type"] = "sql"

        return QueryResponse(**result)

    except Exception as e:
        return QueryResponse(
            success=False,
            question=request.question,
            error=str(e)
        )


@app.post("/search/vector", response_model=VectorSearchResponse)
async def vector_search(request: VectorSearchRequest):
    """
    벡터 기반 의미 검색

    Args:
        request: 검색 요청
            - query: 검색어 (자연어)
            - k: 반환할 결과 수
            - min_views: 최소 조회수 필터
            - region: 지역 필터
            - format_type: 포맷 타입 필터

    Returns:
        유사 콘텐츠 목록
    """
    if not vector_agent:
        raise HTTPException(
            status_code=503,
            detail="벡터 검색이 아직 활성화되지 않았습니다. 스키마 설정이 필요합니다."
        )

    try:
        result = vector_agent.search_similar_videos(
            query=request.query,
            k=request.k,
            min_views=request.min_views,
            region=request.region,
            format_type=request.format_type
        )
        return VectorSearchResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/search/hybrid")
async def hybrid_search(request: QueryRequest):
    """
    하이브리드 검색 (SQL 통계 + 벡터 의미 검색)

    경영진용 복합 질문에 최적화
    """
    if not hybrid_agent:
        raise HTTPException(
            status_code=503,
            detail="하이브리드 검색이 아직 활성화되지 않았습니다. 스키마 설정이 필요합니다."
        )

    try:
        result = hybrid_agent.query(request.question)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tables", response_model=List[str])
async def get_tables():
    """사용 가능한 테이블 목록 조회"""
    try:
        tables = agent.get_available_tables() if agent else db.get_table_names()
        return tables
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/schema/{table_name}")
async def get_table_schema(table_name: str):
    """특정 테이블의 스키마 조회"""
    if not agent:
        raise HTTPException(status_code=500, detail="Agent가 초기화되지 않았습니다")

    try:
        schema = agent.get_table_schema(table_name)
        return {"table_name": table_name, "schema": schema}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats/overview", response_model=StatsResponse)
async def get_overview_stats():
    """전체 통계 개요"""
    if not agent:
        raise HTTPException(status_code=500, detail="Agent가 초기화되지 않았습니다")

    try:
        # 간단한 통계 쿼리 실행
        total_videos = agent.query("전체 영상 개수는?")
        total_views = agent.query("총 조회수는?")
        avg_views = agent.query("평균 조회수는?")
        total_creators = agent.query("전체 크리에이터 수는?")

        # 결과에서 숫자 추출 (간단한 파싱)
        import re

        def extract_number(text: str) -> int:
            numbers = re.findall(r'\d+', text.replace(',', ''))
            return int(numbers[0]) if numbers else 0

        return StatsResponse(
            total_videos=extract_number(total_videos.get("answer", "0")),
            total_views=extract_number(total_views.get("answer", "0")),
            avg_views=float(extract_number(avg_views.get("answer", "0"))),
            total_creators=extract_number(total_creators.get("answer", "0"))
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/examples")
async def get_example_questions():
    """예제 질문 목록 - 경영진 질문 포함"""
    return {
        # 기존 카테고리
        "basic": [
            "전체 영상 개수는?",
            "평균 조회수는?",
            "조회수 중간값은?"
        ],
        "distribution": [
            "조회수 100만 이상인 영상은 몇 개?",
            "조회수 밴드별 분포는?",
            "바이럴 영상 비율은?"
        ],
        "time_series": [
            "월별 조회수 추이는?",
            "최근 3개월 통계는?",
            "성장률이 가장 높은 달은?"
        ],
        "format": [
            "가장 인기있는 포맷은?",
            "Tutorial 포맷의 평균 조회수는?",
            "Hook 패턴별 성과는?"
        ],
        "regional": [
            "지역별 영상 개수는?",
            "평균 조회수가 가장 높은 국가는?",
            "미국의 바이럴 비율은?"
        ],
        "creator": [
            "크리에이터 티어별 분포는?",
            "재참여율은?",
            "상위 10명의 크리에이터는?"
        ],
        # 경영진용 질문 (Tier 1)
        "executive": [
            "전체 12,000개 영상에서 월별 조회수 성장률 추이는?",
            "전체 영상 중 10만/50만/100만/1000만 조회수 비중은?",
            "나노·마이크로 크리에이터(1k~50k) 비중은?",
            "조회수 상위 1%의 크리에이터 팔로워 수 분포는?",
            "북미, 동남아, 유럽 등 주요 국가별 분포는?",
            "상위 크리에이터 Top100의 평균 ER은?",
            "불닭 관련 영상을 3회 이상 올린 재참여율은?"
        ],
        # 벡터 검색용 질문
        "semantic_search": [
            "치즈를 추가한 레시피 영상 찾아줘",
            "고통스러운 반응을 보이는 영상 예시",
            "까르보 해킹 관련 콘텐츠",
            "밀크 핵 레시피가 포함된 영상"
        ],
        # 하이브리드 질문
        "hybrid": [
            "레시피 변형 영상이 챌린지보다 바이럴 성공률이 높은가?",
            "치즈 추가 레시피의 평균 조회수와 대표 사례는?",
            "동남아 시장에서 인기 있는 콘텐츠 유형과 예시"
        ]
    }


@app.get("/search/status")
async def get_search_status():
    """검색 기능 상태 확인"""
    return {
        "sql_agent": agent is not None,
        "vector_agent": vector_agent is not None,
        "hybrid_agent": hybrid_agent is not None,
        "available_modes": [
            "sql" if agent else None,
            "vector" if vector_agent else None,
            "hybrid" if hybrid_agent else None
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
