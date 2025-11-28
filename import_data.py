"""
Firebase export JSON 데이터를 Supabase PostgreSQL로 import하는 스크립트
"""
import json
from datetime import datetime
from typing import List, Dict, Any
from supabase import Client
from config import settings
from database import db


def parse_firestore_timestamp(timestamp_data: Dict[str, Any]) -> datetime:
    """
    Firestore timestamp 형식을 Python datetime으로 변환

    Args:
        timestamp_data: {"type": "firestore/timestamp/1.0", "seconds": ..., "nanoseconds": ...}

    Returns:
        datetime 객체
    """
    if isinstance(timestamp_data, dict) and "seconds" in timestamp_data:
        seconds = timestamp_data["seconds"]
        return datetime.fromtimestamp(seconds)
    elif isinstance(timestamp_data, str):
        # ISO 형식 문자열인 경우
        return datetime.fromisoformat(timestamp_data.replace('Z', '+00:00'))
    else:
        return None


def transform_raw_data(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Firebase export raw data를 Supabase 테이블 형식으로 변환

    Args:
        raw_data: Firebase에서 export한 원본 데이터

    Returns:
        변환된 데이터
    """
    # uploadedAt 파싱
    uploaded_at_seconds = None
    uploaded_at_nanoseconds = None
    if "uploadedAt" in raw_data and isinstance(raw_data["uploadedAt"], dict):
        uploaded_at_seconds = raw_data["uploadedAt"].get("seconds")
        uploaded_at_nanoseconds = raw_data["uploadedAt"].get("nanoseconds")

    # uploadedTimestamp 파싱
    uploaded_timestamp = None
    if "uploadedTimestamp" in raw_data:
        try:
            uploaded_timestamp = datetime.fromisoformat(
                raw_data["uploadedTimestamp"].replace('Z', '+00:00')
            )
        except:
            pass

    # content_date 파싱
    content_date = None
    if "content_date" in raw_data:
        try:
            content_date = datetime.strptime(raw_data["content_date"], "%Y-%m-%d").date()
        except:
            pass

    # videoDownloadedAt 파싱
    video_downloaded_at_seconds = None
    video_downloaded_at_nanoseconds = None
    if "videoDownloadedAt" in raw_data and isinstance(raw_data["videoDownloadedAt"], dict):
        video_downloaded_at_seconds = raw_data["videoDownloadedAt"].get("seconds")
        video_downloaded_at_nanoseconds = raw_data["videoDownloadedAt"].get("nanoseconds")

    # thumbnailProcessedAt 파싱
    thumbnail_processed_at_seconds = None
    thumbnail_processed_at_nanoseconds = None
    if "thumbnailProcessedAt" in raw_data and isinstance(raw_data["thumbnailProcessedAt"], dict):
        thumbnail_processed_at_seconds = raw_data["thumbnailProcessedAt"].get("seconds")
        thumbnail_processed_at_nanoseconds = raw_data["thumbnailProcessedAt"].get("nanoseconds")

    # analysisUpdatedAt 파싱
    analysis_updated_at_seconds = None
    analysis_updated_at_nanoseconds = None
    if "analysisUpdatedAt" in raw_data and isinstance(raw_data["analysisUpdatedAt"], dict):
        analysis_updated_at_seconds = raw_data["analysisUpdatedAt"].get("seconds")
        analysis_updated_at_nanoseconds = raw_data["analysisUpdatedAt"].get("nanoseconds")

    return {
        # 기본 식별자
        "id": int(raw_data.get("id", 0)),
        "content_link": raw_data.get("content_link"),
        "kol_link": raw_data.get("kol_link"),
        "data_origin": raw_data.get("data_origin", "TikTok"),

        # 크리에이터 정보
        "influencer": raw_data.get("influencer", "Unknown"),
        "subscribers": raw_data.get("subscribers", 0),
        "region": raw_data.get("region"),
        "creator_follower_band": raw_data.get("creator_follower_band"),

        # 콘텐츠 정보
        "content": raw_data.get("content"),
        "tags": raw_data.get("tags", ""),
        "type": raw_data.get("type"),

        # 인게이지먼트 메트릭
        "views": raw_data.get("views", 0),
        "likes": raw_data.get("likes", 0),
        "comments": raw_data.get("comments", 0),
        "engagement_rate": raw_data.get("engagement_rate", 0),

        # 프로모션 정보
        "promotion_type": raw_data.get("promotion_type"),
        "estimated_cost": raw_data.get("estimated_cost"),
        "cpm": raw_data.get("cpm"),

        # 영상 분석
        "video_format_type": raw_data.get("video_format_type"),
        "hook_pattern": raw_data.get("hook_pattern"),
        "virality_theme": raw_data.get("virality_theme"),
        "reaction_topic": raw_data.get("reaction_topic"),
        "cooking_method": raw_data.get("cooking_method"),
        "core_motivation": raw_data.get("core_motivation"),
        "engagement_trigger": raw_data.get("engagement_trigger"),
        "consumption_time_band": raw_data.get("consumption_time_band"),

        # 브랜드 관련
        "brand_mention_presence": raw_data.get("brand_mention_presence", False),
        "key_added_ingredients": raw_data.get("key_added_ingredients"),

        # AI 분석 메타데이터
        "rag_summary_narrative": raw_data.get("rag_summary_narrative"),
        "evidence_timestamps": raw_data.get("evidence_timestamps"),
        "confidence_level": raw_data.get("confidence_level"),

        # 미디어 파일
        "video_storage_url": raw_data.get("videoStorageUrl"),
        "thumbnail_storage_url": raw_data.get("thumbnailStorageUrl"),

        # 날짜 정보
        "content_date": content_date,
        "uploaded_timestamp": uploaded_timestamp,

        # Firebase 타임스탬프 (원본 보존)
        "uploaded_at_seconds": uploaded_at_seconds,
        "uploaded_at_nanoseconds": uploaded_at_nanoseconds,
        "video_downloaded_at_seconds": video_downloaded_at_seconds,
        "video_downloaded_at_nanoseconds": video_downloaded_at_nanoseconds,
        "thumbnail_processed_at_seconds": thumbnail_processed_at_seconds,
        "thumbnail_processed_at_nanoseconds": thumbnail_processed_at_nanoseconds,
        "analysis_updated_at_seconds": analysis_updated_at_seconds,
        "analysis_updated_at_nanoseconds": analysis_updated_at_nanoseconds,
    }


def import_from_json(json_file_path: str) -> int:
    """
    JSON 파일에서 데이터를 읽어 Supabase에 저장

    Args:
        json_file_path: JSON 파일 경로

    Returns:
        저장된 레코드 수
    """
    # Supabase 클라이언트 연결
    supabase: Client = db.connect_supabase()

    # JSON 파일 읽기
    with open(json_file_path, 'r', encoding='utf-8') as f:
        raw_data_list = json.load(f)

    if not isinstance(raw_data_list, list):
        raw_data_list = [raw_data_list]

    print(f"📁 총 {len(raw_data_list)}개의 레코드를 읽었습니다.")

    # 데이터 변환
    transformed_data = []
    for raw_data in raw_data_list:
        try:
            transformed = transform_raw_data(raw_data)
            transformed_data.append(transformed)
        except Exception as e:
            print(f"⚠️  데이터 변환 오류: {e}")
            print(f"   문제된 데이터 ID: {raw_data.get('id', 'Unknown')}")

    print(f"✅ {len(transformed_data)}개의 레코드를 변환했습니다.")

    # Supabase에 일괄 삽입 (upsert 사용)
    inserted_count = 0
    batch_size = 100

    for i in range(0, len(transformed_data), batch_size):
        batch = transformed_data[i:i + batch_size]

        try:
            result = supabase.table("tiktok_videos").upsert(
                batch,
                on_conflict="id"
            ).execute()

            inserted_count += len(batch)
            print(f"📊 진행: {inserted_count}/{len(transformed_data)} 레코드 저장됨")

        except Exception as e:
            print(f"❌ 배치 저장 오류: {e}")
            # 개별적으로 재시도
            for record in batch:
                try:
                    supabase.table("tiktok_videos").upsert(
                        record,
                        on_conflict="id"
                    ).execute()
                    inserted_count += 1
                except Exception as e2:
                    print(f"   ⚠️  ID {record.get('id')} 저장 실패: {e2}")

    print(f"\n✅ 총 {inserted_count}개의 레코드가 Supabase에 저장되었습니다!")
    return inserted_count


def validate_data():
    """Supabase에 저장된 데이터 검증"""
    supabase: Client = db.connect_supabase()

    # 총 레코드 수
    result = supabase.table("tiktok_videos").select("count", count="exact").execute()
    print(f"\n📊 데이터베이스 통계:")
    print(f"   총 레코드 수: {result.count}")

    # 샘플 데이터 조회
    sample = supabase.table("tiktok_videos").select("*").limit(5).execute()
    print(f"\n📋 샘플 데이터 (처음 5개):")
    for i, record in enumerate(sample.data, 1):
        print(f"   [{i}] {record.get('influencer')} - {record.get('views'):,} views ({record.get('region')})")

    # 통계 요약
    stats = supabase.table("tiktok_videos").select("views, engagement_rate").execute()
    if stats.data:
        total_views = sum(r['views'] for r in stats.data)
        avg_views = total_views / len(stats.data)
        print(f"\n📈 전체 통계:")
        print(f"   총 조회수: {total_views:,}")
        print(f"   평균 조회수: {avg_views:,.0f}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python import_data.py <json_file_path>")
        print("예제: python import_data.py data/tiktok_videos.json")
        sys.exit(1)

    json_file = sys.argv[1]

    print("=" * 60)
    print("🚀 Firebase Export → Supabase Import")
    print("=" * 60)
    print()

    try:
        count = import_from_json(json_file)
        validate_data()
    except Exception as e:
        print(f"\n❌ Import 실패: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
