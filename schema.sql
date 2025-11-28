-- TikTok 불닭 콘텐츠 분석을 위한 Supabase (PostgreSQL) 스키마
-- Firebase export 데이터를 Supabase로 import

DROP TABLE IF EXISTS tiktok_videos CASCADE;

CREATE TABLE tiktok_videos (
    -- 기본 식별자
    id BIGINT PRIMARY KEY,
    content_link TEXT,
    kol_link TEXT,
    data_origin VARCHAR(50) DEFAULT 'TikTok',

    -- 크리에이터 정보
    influencer TEXT NOT NULL,
    subscribers INTEGER DEFAULT 0,
    region VARCHAR(100),
    creator_follower_band VARCHAR(50),

    -- 콘텐츠 정보
    content TEXT,
    tags TEXT,
    type VARCHAR(100),

    -- 인게이지먼트 메트릭
    views BIGINT DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    engagement_rate DECIMAL(10, 4) DEFAULT 0,

    -- 프로모션 정보
    promotion_type VARCHAR(50),
    estimated_cost INTEGER,
    cpm INTEGER,

    -- 영상 분석 (AI 분석 결과)
    video_format_type VARCHAR(100),        -- Tutorial, Review, Challenge, POV 등
    hook_pattern VARCHAR(100),             -- Text_Hook, Visual_Hook 등
    virality_theme VARCHAR(100),           -- Hack, Taste, Challenge 등
    reaction_topic VARCHAR(100),           -- Recipe_Hack, Flavor, Spiciness 등
    cooking_method VARCHAR(100),           -- Boil_Drain, Not_Shown, Stir_Fry 등
    core_motivation VARCHAR(100),          -- Taste_Enjoyment, Challenge, Curiosity 등
    engagement_trigger VARCHAR(100),       -- None, Music, Text 등
    consumption_time_band VARCHAR(50),     -- Snack, Dinner, Lunch 등

    -- 브랜드 관련
    brand_mention_presence BOOLEAN DEFAULT FALSE,
    key_added_ingredients TEXT,

    -- AI 분석 메타데이터
    rag_summary_narrative TEXT,            -- AI가 생성한 영상 요약
    evidence_timestamps TEXT,              -- 증거 타임스탬프
    confidence_level VARCHAR(20),          -- High, Medium, Low

    -- 미디어 파일
    video_storage_url TEXT,                -- Firebase Storage URL
    thumbnail_storage_url TEXT,

    -- 날짜 정보
    content_date DATE,
    uploaded_timestamp TIMESTAMP,

    -- Firebase 타임스탬프 (원본 보존)
    uploaded_at_seconds BIGINT,
    uploaded_at_nanoseconds INTEGER,
    video_downloaded_at_seconds BIGINT,
    video_downloaded_at_nanoseconds INTEGER,
    thumbnail_processed_at_seconds BIGINT,
    thumbnail_processed_at_nanoseconds INTEGER,
    analysis_updated_at_seconds BIGINT,
    analysis_updated_at_nanoseconds INTEGER,

    -- 메타데이터
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 인덱스 생성 (쿼리 성능 최적화)
CREATE INDEX idx_videos_views ON tiktok_videos(views DESC);
CREATE INDEX idx_videos_engagement ON tiktok_videos(engagement_rate DESC);
CREATE INDEX idx_videos_content_date ON tiktok_videos(content_date);
CREATE INDEX idx_videos_region ON tiktok_videos(region);
CREATE INDEX idx_videos_influencer ON tiktok_videos(influencer);
CREATE INDEX idx_videos_format_type ON tiktok_videos(video_format_type);
CREATE INDEX idx_videos_virality_theme ON tiktok_videos(virality_theme);
CREATE INDEX idx_videos_hook_pattern ON tiktok_videos(hook_pattern);
CREATE INDEX idx_videos_brand_mention ON tiktok_videos(brand_mention_presence);

-- 뷰 1: 조회수 밴드별 분류
CREATE OR REPLACE VIEW v_videos_by_view_band AS
SELECT
    *,
    CASE
        WHEN views < 10000 THEN '0-10k'
        WHEN views < 100000 THEN '10k-100k'
        WHEN views < 1000000 THEN '100k-1M'
        WHEN views < 10000000 THEN '1M-10M'
        ELSE '10M+'
    END as view_band,
    CASE
        WHEN views >= 100000 THEN true
        ELSE false
    END as is_viral
FROM tiktok_videos;

-- 뷰 2: 크리에이터 티어별 분류
CREATE OR REPLACE VIEW v_videos_by_creator_tier AS
SELECT
    *,
    CASE
        WHEN subscribers < 1000 THEN 'nano (<1k)'
        WHEN subscribers < 50000 THEN 'micro (1k-50k)'
        WHEN subscribers < 500000 THEN 'mid (50k-500k)'
        WHEN subscribers < 1000000 THEN 'macro (500k-1M)'
        ELSE 'mega (1M+)'
    END as creator_tier
FROM tiktok_videos;

-- 뷰 3: 월별 통계 (성장률 포함)
CREATE OR REPLACE VIEW v_monthly_statistics AS
SELECT
    DATE_TRUNC('month', content_date) as month,
    COUNT(*) as total_videos,
    SUM(views) as total_views,
    AVG(views)::BIGINT as avg_views,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY views) as median_views,
    SUM(likes) as total_likes,
    SUM(comments) as total_comments,
    AVG(engagement_rate) as avg_engagement_rate,
    COUNT(DISTINCT influencer) as unique_creators,
    LAG(SUM(views)) OVER (ORDER BY DATE_TRUNC('month', content_date)) as prev_month_views
FROM tiktok_videos
WHERE content_date IS NOT NULL
GROUP BY DATE_TRUNC('month', content_date)
ORDER BY month DESC;

-- 뷰 4: 지역별 통계
CREATE OR REPLACE VIEW v_regional_statistics AS
SELECT
    region,
    COUNT(*) as total_videos,
    SUM(views) as total_views,
    AVG(views)::BIGINT as avg_views,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY views) as median_views,
    AVG(engagement_rate) as avg_engagement_rate,
    COUNT(DISTINCT influencer) as unique_creators,
    COUNT(CASE WHEN views >= 1000000 THEN 1 END) as videos_1m_plus,
    COUNT(CASE WHEN views >= 100000 AND views < 1000000 THEN 1 END) as videos_100k_1m,
    COUNT(CASE WHEN views >= 10000 AND views < 100000 THEN 1 END) as videos_10k_100k,
    COUNT(CASE WHEN views < 10000 THEN 1 END) as videos_under_10k
FROM tiktok_videos
WHERE region IS NOT NULL
GROUP BY region
ORDER BY total_views DESC;

-- 뷰 5: 크리에이터 통계
CREATE OR REPLACE VIEW v_creator_statistics AS
SELECT
    influencer,
    region,
    subscribers,
    COUNT(*) as video_count,
    SUM(views) as total_views,
    AVG(views)::BIGINT as avg_views,
    AVG(engagement_rate) as avg_engagement_rate,
    MAX(views) as max_views,
    MIN(views) as min_views,
    CASE WHEN COUNT(*) >= 3 THEN true ELSE false END as is_recurring_creator,
    MAX(content_date) as last_upload_date
FROM tiktok_videos
GROUP BY influencer, region, subscribers
ORDER BY total_views DESC;

-- 뷰 6: 포맷 유형별 통계
CREATE OR REPLACE VIEW v_format_statistics AS
SELECT
    video_format_type,
    COUNT(*) as total_videos,
    SUM(views) as total_views,
    AVG(views)::BIGINT as avg_views,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY views) as median_views,
    AVG(engagement_rate) as avg_engagement_rate,
    COUNT(CASE WHEN views >= 100000 THEN 1 END)::FLOAT / NULLIF(COUNT(*)::FLOAT, 0) as viral_rate
FROM tiktok_videos
WHERE video_format_type IS NOT NULL
GROUP BY video_format_type
ORDER BY total_views DESC;

-- 뷰 7: Hook 패턴별 통계
CREATE OR REPLACE VIEW v_hook_pattern_statistics AS
SELECT
    hook_pattern,
    COUNT(*) as total_videos,
    AVG(views)::BIGINT as avg_views,
    AVG(engagement_rate) as avg_engagement_rate,
    COUNT(CASE WHEN views >= 100000 THEN 1 END) as viral_count
FROM tiktok_videos
WHERE hook_pattern IS NOT NULL
GROUP BY hook_pattern
ORDER BY avg_views DESC;

-- 뷰 8: 바이럴리티 테마별 통계
CREATE OR REPLACE VIEW v_virality_theme_statistics AS
SELECT
    virality_theme,
    COUNT(*) as total_videos,
    AVG(views)::BIGINT as avg_views,
    AVG(engagement_rate) as avg_engagement_rate,
    COUNT(CASE WHEN views >= 1000000 THEN 1 END) as mega_viral_count
FROM tiktok_videos
WHERE virality_theme IS NOT NULL
GROUP BY virality_theme
ORDER BY avg_views DESC;

-- 뷰 9: 상위 1% 영상 분석
CREATE OR REPLACE VIEW v_top_1_percent_videos AS
SELECT *
FROM tiktok_videos
WHERE views >= (
    SELECT PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY views)
    FROM tiktok_videos
)
ORDER BY views DESC;

-- 뷰 10: 브랜드 언급 vs 비언급 비교
CREATE OR REPLACE VIEW v_brand_mention_comparison AS
SELECT
    brand_mention_presence,
    COUNT(*) as total_videos,
    AVG(views)::BIGINT as avg_views,
    AVG(engagement_rate) as avg_engagement_rate,
    COUNT(CASE WHEN views >= 100000 THEN 1 END) as viral_count
FROM tiktok_videos
GROUP BY brand_mention_presence;
