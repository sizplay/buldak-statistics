"""
통계 검색 AI Agent 메인 실행 파일
"""
from agent import StatisticsAgent, CustomStatisticsAgent
from database import db


def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("📊 Supabase 통계 검색 AI Agent")
    print("=" * 60)
    print()

    # 데이터베이스 연결 테스트
    print("🔍 데이터베이스 연결 중...")
    try:
        tables = db.get_table_names()
        print(f"✅ 연결 성공! 사용 가능한 테이블: {len(tables)}개")
        print(f"   테이블 목록: {', '.join(tables)}")
        print()
    except Exception as e:
        print(f"❌ 데이터베이스 연결 실패: {e}")
        return

    # Agent 초기화
    print("🤖 AI Agent 초기화 중...")
    try:
        # 한국어 커스텀 프롬프트를 사용하는 Agent
        agent = CustomStatisticsAgent(model_name="gemini-1.5-pro")
        print("✅ Agent 초기화 완료!")
        print()
    except Exception as e:
        print(f"❌ Agent 초기화 실패: {e}")
        return

    # 대화형 인터페이스
    print("=" * 60)
    print("💬 질문을 입력하세요 (종료: 'quit' 또는 'exit')")
    print("=" * 60)
    print()

    while True:
        try:
            question = input("질문: ").strip()

            if question.lower() in ['quit', 'exit', '종료']:
                print("\n👋 프로그램을 종료합니다.")
                break

            if not question:
                continue

            # 특수 명령어 처리
            if question == '/tables':
                tables = agent.get_available_tables()
                print(f"\n📋 사용 가능한 테이블: {', '.join(tables)}\n")
                continue

            if question.startswith('/schema '):
                table_name = question.split(' ', 1)[1]
                schema = agent.get_table_schema(table_name)
                print(f"\n📄 테이블 스키마:\n{schema}\n")
                continue

            # AI Agent 쿼리 실행
            print("\n🔄 처리 중...\n")
            result = agent.query(question)

            if result["success"]:
                print("=" * 60)
                print("✅ 결과:")
                print("=" * 60)
                print(result["answer"])
                print()
            else:
                print(f"\n❌ 오류 발생: {result['error']}\n")

        except KeyboardInterrupt:
            print("\n\n👋 프로그램을 종료합니다.")
            break
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}\n")


if __name__ == "__main__":
    main()
