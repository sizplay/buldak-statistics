"""
TikTok 불닭 콘텐츠 통계 검색 AI Agent 사용 예제
실제 비즈니스 질문 기반
"""
from agent import CustomStatisticsAgent


def run_query(agent, question: str):
    """질문 실행 및 결과 출력"""
    print(f"\n{'='*80}")
    print(f"질문: {question}")
    print(f"{'='*80}")

    result = agent.query(question)

    if result["success"]:
        print(f"\n답변:\n{result['answer']}\n")
    else:
        print(f"\n❌ 오류: {result['error']}\n")


def example_basic_statistics():
    """기본 통계 쿼리 예제"""
    print("\n" + "="*80)
    print("📊 예제 1: 기본 통계 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "전체 영상 개수는 몇 개인가요?",
        "전체 영상의 총 조회수는 얼마인가요?",
        "평균 조회수와 중간값(Median) 조회수는 각각 얼마인가요?",
        "불닭 콘텐츠의 조회수 중간값(Median)과 평균값(Mean)의 차이는 무엇이며 이는 '바이럴 구조'를 시사하는가?",
    ]

    for q in questions:
        run_query(agent, q)


def example_view_distribution():
    """조회수 분포 분석 예제"""
    print("\n" + "="*80)
    print("📈 예제 2: 조회수 밴드별 분포 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "전체 영상 중 10만/50만/100만/1000만 조회수 비중은 어떻게 되는가?",
        "바이럴이 터지기 쉬운 조회수 밴드별(0~10k/10~100k/100~1M/1M+) 분포는 어떻게 되는가?",
        "조회수 1M 이상인 영상은 전체의 몇 %인가요?",
    ]

    for q in questions:
        run_query(agent, q)


def example_time_series():
    """시계열 분석 예제"""
    print("\n" + "="*80)
    print("📅 예제 3: 시계열 및 성장률 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "월별 조회수 성장률 추이는 어떻게 나타나는가?",
        "전체 영상의 바이럴 딥 스팟(특정 시기 급증)은 언제 발생하였는가?",
        "최근 3개월간 월별 영상 개수와 평균 조회수는?",
    ]

    for q in questions:
        run_query(agent, q)


def example_format_analysis():
    """포맷 및 콘텐츠 분석 예제"""
    print("\n" + "="*80)
    print("🎬 예제 4: 영상 포맷 및 콘텐츠 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "조회수 상위 1% 영상에서 공통적으로 사용된 포맷 유형은 무엇인가? (Tutorial/Review/Challenge 등)",
        "video_format_type별 평균 조회수와 바이럴 비율은?",
        "가장 성과가 좋은 Hook 패턴(hook_pattern)은 무엇인가요?",
        "virality_theme별로 평균 조회수가 가장 높은 것은?",
    ]

    for q in questions:
        run_query(agent, q)


def example_regional_analysis():
    """지역별 분석 예제"""
    print("\n" + "="*80)
    print("🌍 예제 5: 지역별 분포 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "북미, 동남아, 유럽 등 주요 국가별 분포는 어떻게 되는가?",
        "지역별 평균 조회수가 가장 높은 국가는?",
        "지역별 영상 개수 상위 10개 국가는?",
        "각 지역별 바이럴 영상(100k+ 조회수) 비율은?",
    ]

    for q in questions:
        run_query(agent, q)


def example_creator_analysis():
    """크리에이터 분석 예제"""
    print("\n" + "="*80)
    print("👥 예제 6: 크리에이터 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "영상 업로더 중 나노·마이크로 크리에이터(1k~50k) 비중은?",
        "조회수 상위 1%의 크리에이터 팔로워 수 분포는?",
        "불닭 관련 영상을 3회 이상 올린 재참여율은?",
        "크리에이터 지역 분포(미국/유럽/아시아 등)는?",
        "가장 많은 영상을 올린 크리에이터 Top 10은?",
    ]

    for q in questions:
        run_query(agent, q)


def example_engagement_analysis():
    """인게이지먼트 분석 예제"""
    print("\n" + "="*80)
    print("💬 예제 7: 인게이지먼트 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "평균 engagement_rate가 가장 높은 영상 포맷은?",
        "댓글 수가 가장 많은 상위 10개 영상의 특징은?",
        "likes 대비 views 비율이 가장 높은 영상들의 공통점은?",
    ]

    for q in questions:
        run_query(agent, q)


def example_brand_analysis():
    """브랜드 분석 예제"""
    print("\n" + "="*80)
    print("🏷️ 예제 8: 브랜드 관련 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "브랜드 언급(brand_mention_presence)이 있는 영상과 없는 영상의 평균 조회수 차이는?",
        "가장 자주 추가되는 재료(key_added_ingredients)는 무엇인가요?",
        "Cheese를 추가한 영상의 평균 조회수는?",
    ]

    for q in questions:
        run_query(agent, q)


def example_advanced_analysis():
    """고급 분석 예제"""
    print("\n" + "="*80)
    print("🔬 예제 9: 고급 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "cooking_method별 평균 조회수와 인게이지먼트율 비교",
        "reaction_topic이 'Recipe_Hack'인 영상들의 바이럴 성공률은?",
        "core_motivation별 영상 분포와 평균 조회수는?",
        "confidence_level이 'High'인 영상들의 평균 성과는?",
    ]

    for q in questions:
        run_query(agent, q)


def example_correlation_analysis():
    """상관관계 분석 예제"""
    print("\n" + "="*80)
    print("🔗 예제 10: 상관관계 분석")
    print("="*80)

    agent = CustomStatisticsAgent()

    questions = [
        "구독자 수(subscribers)와 영상 조회수(views) 간의 상관관계는?",
        "브랜드 언급이 있고 Recipe_Hack 포맷인 영상들의 평균 성과는?",
        "Tutorial 포맷이면서 Cheese를 추가한 영상들의 바이럴 비율은?",
    ]

    for q in questions:
        run_query(agent, q)


if __name__ == "__main__":
    # 원하는 예제를 주석 해제하여 실행하세요

    example_basic_statistics()
    # example_view_distribution()
    # example_time_series()
    # example_format_analysis()
    # example_regional_analysis()
    # example_creator_analysis()
    # example_engagement_analysis()
    # example_brand_analysis()
    # example_advanced_analysis()
    # example_correlation_analysis()
