"""
벡터 검색 에이전트 - pgvector를 사용한 의미 기반 검색
"""
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres.vectorstores import PGVector
from langchain.schema import Document
from config import settings
from typing import Optional


class VectorSearchAgent:
    """의미 기반 벡터 검색 에이전트"""

    # TODO: 스키마 확정 후 실제 컬럼명으로 변경
    EMBEDDING_COLUMNS = {
        "content": "content_embedding",      # 영상 설명/캡션 임베딩
        "summary": "summary_embedding",      # AI 요약 임베딩
    }

    def __init__(
        self,
        collection_name: str = "tiktok_videos",
        embedding_model: str = "models/embedding-001"
    ):
        """
        Args:
            collection_name: 벡터 저장소 컬렉션명
            embedding_model: Google 임베딩 모델명
        """
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        self.embeddings = None
        self.vector_store = None
        self._initialize()

    def _initialize(self):
        """임베딩 모델 및 벡터 저장소 초기화"""
        # Google Generative AI 임베딩 초기화
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=self.embedding_model,
            google_api_key=settings.google_api_key
        )

        # PGVector 연결
        # TODO: 스키마 확정 후 connection string 확인
        self.vector_store = PGVector(
            embeddings=self.embeddings,
            collection_name=self.collection_name,
            connection=settings.database_url,
            use_jsonb=True
        )

    def similarity_search(
        self,
        query: str,
        k: int = 10,
        filter_dict: Optional[dict] = None
    ) -> list[dict]:
        """
        의미 기반 유사도 검색

        Args:
            query: 검색 쿼리 (자연어)
            k: 반환할 결과 수
            filter_dict: 메타데이터 필터 (예: {"region": "US"})

        Returns:
            유사한 문서 목록
        """
        try:
            if filter_dict:
                results = self.vector_store.similarity_search_with_score(
                    query=query,
                    k=k,
                    filter=filter_dict
                )
            else:
                results = self.vector_store.similarity_search_with_score(
                    query=query,
                    k=k
                )

            return [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": score
                }
                for doc, score in results
            ]

        except Exception as e:
            return {"error": str(e), "results": []}

    def search_similar_videos(
        self,
        query: str,
        k: int = 10,
        min_views: Optional[int] = None,
        region: Optional[str] = None,
        format_type: Optional[str] = None
    ) -> dict:
        """
        영상 검색 (필터 옵션 포함)

        Args:
            query: 검색어 (예: "치즈 추가 레시피", "고통스러운 반응")
            k: 반환할 결과 수
            min_views: 최소 조회수 필터
            region: 지역 필터
            format_type: 포맷 타입 필터

        Returns:
            검색 결과
        """
        # 필터 구성
        filter_dict = {}
        if min_views:
            filter_dict["views"] = {"$gte": min_views}
        if region:
            filter_dict["region"] = region
        if format_type:
            filter_dict["video_format_type"] = format_type

        results = self.similarity_search(
            query=query,
            k=k,
            filter_dict=filter_dict if filter_dict else None
        )

        return {
            "success": True,
            "query": query,
            "filters": filter_dict,
            "count": len(results),
            "results": results
        }

    def find_similar_to_video(
        self,
        video_id: int,
        k: int = 10
    ) -> dict:
        """
        특정 영상과 유사한 영상 찾기

        Args:
            video_id: 기준 영상 ID
            k: 반환할 결과 수

        Returns:
            유사 영상 목록
        """
        # TODO: 스키마 확정 후 구현
        # 1. video_id로 해당 영상의 임베딩 조회
        # 2. 해당 임베딩으로 유사도 검색
        pass

    async def embed_and_store(
        self,
        documents: list[Document]
    ) -> bool:
        """
        문서를 임베딩하여 벡터 저장소에 저장

        Args:
            documents: 저장할 문서 목록

        Returns:
            성공 여부
        """
        try:
            self.vector_store.add_documents(documents)
            return True
        except Exception as e:
            print(f"임베딩 저장 실패: {e}")
            return False


class VideoEmbeddingService:
    """영상 데이터 임베딩 서비스 - 배치 처리용"""

    def __init__(self):
        self.agent = VectorSearchAgent()

    def create_document_from_video(self, video_data: dict) -> Document:
        """
        영상 데이터를 LangChain Document로 변환

        Args:
            video_data: 영상 데이터 딕셔너리

        Returns:
            Document 객체
        """
        # 임베딩할 텍스트 구성
        # TODO: 스키마 확정 후 필드명 조정
        text_parts = []

        if video_data.get("content"):
            text_parts.append(video_data["content"])
        if video_data.get("rag_summary_narrative"):
            text_parts.append(video_data["rag_summary_narrative"])
        if video_data.get("tags"):
            text_parts.append(video_data["tags"])

        content = " ".join(text_parts)

        # 메타데이터 구성
        metadata = {
            "id": video_data.get("id"),
            "influencer": video_data.get("influencer"),
            "views": video_data.get("views"),
            "region": video_data.get("region"),
            "video_format_type": video_data.get("video_format_type"),
            "virality_theme": video_data.get("virality_theme"),
            "content_date": str(video_data.get("content_date")) if video_data.get("content_date") else None,
        }

        return Document(page_content=content, metadata=metadata)

    def batch_embed_videos(self, videos: list[dict], batch_size: int = 100) -> dict:
        """
        영상 데이터 배치 임베딩

        Args:
            videos: 영상 데이터 목록
            batch_size: 배치 크기

        Returns:
            처리 결과
        """
        total = len(videos)
        processed = 0
        errors = []

        for i in range(0, total, batch_size):
            batch = videos[i:i + batch_size]
            documents = [self.create_document_from_video(v) for v in batch]

            try:
                self.agent.vector_store.add_documents(documents)
                processed += len(batch)
                print(f"진행: {processed}/{total}")
            except Exception as e:
                errors.append({"batch": i, "error": str(e)})

        return {
            "total": total,
            "processed": processed,
            "errors": errors
        }
