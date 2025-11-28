-- pgvector 확장을 사용한 벡터 검색 스키마
-- Supabase에서 실행할 SQL 템플릿
-- TODO: 실제 스키마 확정 후 테이블명과 컬럼명 수정

-- 1. pgvector 확장 활성화 (Supabase에서 이미 활성화되어 있을 수 있음)
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. 기존 테이블에 임베딩 컬럼 추가
-- TODO: 실제 테이블명으로 변경 (tiktok_videos 또는 다른 이름)
ALTER TABLE tiktok_videos
ADD COLUMN IF NOT EXISTS content_embedding vector(768);

ALTER TABLE tiktok_videos
ADD COLUMN IF NOT EXISTS summary_embedding vector(768);

-- 3. 벡터 인덱스 생성 (코사인 유사도 기준)
-- IVFFlat 인덱스: 대용량 데이터에 적합 (lists 값은 데이터 크기에 따라 조정)
CREATE INDEX IF NOT EXISTS idx_content_embedding
ON tiktok_videos
USING ivfflat (content_embedding vector_cosine_ops)
WITH (lists = 100);

CREATE INDEX IF NOT EXISTS idx_summary_embedding
ON tiktok_videos
USING ivfflat (summary_embedding vector_cosine_ops)
WITH (lists = 100);

-- 4. 유사도 검색 함수
CREATE OR REPLACE FUNCTION search_similar_videos(
    query_embedding vector(768),
    match_threshold float DEFAULT 0.7,
    match_count int DEFAULT 10
)
RETURNS TABLE (
    id bigint,
    content text,
    influencer text,
    views bigint,
    region varchar,
    video_format_type varchar,
    similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        t.id,
        t.content,
        t.influencer,
        t.views,
        t.region,
        t.video_format_type,
        1 - (t.content_embedding <=> query_embedding) as similarity
    FROM tiktok_videos t
    WHERE t.content_embedding IS NOT NULL
    AND 1 - (t.content_embedding <=> query_embedding) > match_threshold
    ORDER BY t.content_embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- 5. 특정 영상과 유사한 영상 찾기 함수
CREATE OR REPLACE FUNCTION find_similar_to_video(
    target_video_id bigint,
    match_count int DEFAULT 10
)
RETURNS TABLE (
    id bigint,
    content text,
    influencer text,
    views bigint,
    similarity float
)
LANGUAGE plpgsql
AS $$
DECLARE
    target_embedding vector(768);
BEGIN
    -- 대상 영상의 임베딩 가져오기
    SELECT content_embedding INTO target_embedding
    FROM tiktok_videos
    WHERE id = target_video_id;

    IF target_embedding IS NULL THEN
        RAISE EXCEPTION 'Video % has no embedding', target_video_id;
    END IF;

    RETURN QUERY
    SELECT
        t.id,
        t.content,
        t.influencer,
        t.views,
        1 - (t.content_embedding <=> target_embedding) as similarity
    FROM tiktok_videos t
    WHERE t.id != target_video_id
    AND t.content_embedding IS NOT NULL
    ORDER BY t.content_embedding <=> target_embedding
    LIMIT match_count;
END;
$$;

-- 6. 필터 조건과 함께 유사도 검색
CREATE OR REPLACE FUNCTION search_videos_with_filter(
    query_embedding vector(768),
    min_views bigint DEFAULT 0,
    target_region varchar DEFAULT NULL,
    target_format varchar DEFAULT NULL,
    match_count int DEFAULT 10
)
RETURNS TABLE (
    id bigint,
    content text,
    rag_summary_narrative text,
    influencer text,
    views bigint,
    region varchar,
    video_format_type varchar,
    virality_theme varchar,
    similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        t.id,
        t.content,
        t.rag_summary_narrative,
        t.influencer,
        t.views,
        t.region,
        t.video_format_type,
        t.virality_theme,
        1 - (t.content_embedding <=> query_embedding) as similarity
    FROM tiktok_videos t
    WHERE t.content_embedding IS NOT NULL
    AND t.views >= min_views
    AND (target_region IS NULL OR t.region = target_region)
    AND (target_format IS NULL OR t.video_format_type = target_format)
    ORDER BY t.content_embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- 7. 임베딩 통계 뷰
CREATE OR REPLACE VIEW v_embedding_stats AS
SELECT
    COUNT(*) as total_videos,
    COUNT(content_embedding) as videos_with_content_embedding,
    COUNT(summary_embedding) as videos_with_summary_embedding,
    ROUND(COUNT(content_embedding)::numeric / NULLIF(COUNT(*)::numeric, 0) * 100, 2) as content_embedding_coverage,
    ROUND(COUNT(summary_embedding)::numeric / NULLIF(COUNT(*)::numeric, 0) * 100, 2) as summary_embedding_coverage
FROM tiktok_videos;

-- 8. 하이브리드 검색 함수 (SQL 필터 + 벡터 유사도)
CREATE OR REPLACE FUNCTION hybrid_search(
    query_embedding vector(768),
    search_query text DEFAULT '',
    min_views bigint DEFAULT 0,
    target_region varchar DEFAULT NULL,
    match_count int DEFAULT 10
)
RETURNS TABLE (
    id bigint,
    content text,
    influencer text,
    views bigint,
    region varchar,
    video_format_type varchar,
    text_match boolean,
    similarity float,
    combined_score float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        t.id,
        t.content,
        t.influencer,
        t.views,
        t.region,
        t.video_format_type,
        -- 텍스트 매칭 여부
        (search_query = '' OR t.content ILIKE '%' || search_query || '%'
         OR t.rag_summary_narrative ILIKE '%' || search_query || '%') as text_match,
        -- 벡터 유사도
        1 - (t.content_embedding <=> query_embedding) as similarity,
        -- 결합 점수 (유사도 70% + 조회수 정규화 30%)
        (0.7 * (1 - (t.content_embedding <=> query_embedding)) +
         0.3 * (LOG(t.views + 1) / 20)) as combined_score
    FROM tiktok_videos t
    WHERE t.content_embedding IS NOT NULL
    AND t.views >= min_views
    AND (target_region IS NULL OR t.region = target_region)
    ORDER BY combined_score DESC
    LIMIT match_count;
END;
$$;

-- 사용 예시:
-- SELECT * FROM search_similar_videos(
--     '[0.1, 0.2, ...]'::vector(768),  -- 쿼리 임베딩
--     0.7,                               -- 유사도 임계값
--     10                                 -- 결과 수
-- );
