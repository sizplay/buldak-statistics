"""
Supabase 및 데이터베이스 연결 관리
"""
from supabase import create_client, Client
from sqlalchemy import create_engine, MetaData, inspect
from sqlalchemy.engine import Engine
from config import settings


class DatabaseConnection:
    """데이터베이스 연결 관리 클래스"""

    def __init__(self):
        self.supabase_client: Client = None
        self.sql_engine: Engine = None
        self.metadata: MetaData = None

    def connect_supabase(self) -> Client:
        """Supabase 클라이언트 연결"""
        if not self.supabase_client:
            self.supabase_client = create_client(
                settings.supabase_url,
                settings.supabase_key
            )
        return self.supabase_client

    def connect_sql(self) -> Engine:
        """PostgreSQL 엔진 연결 (SQL Agent용) - psycopg3 사용"""
        if not self.sql_engine:
            # psycopg3 드라이버 사용 (Supabase Pooler 호환)
            db_url = settings.database_url.replace('postgresql://', 'postgresql+psycopg://')
            self.sql_engine = create_engine(
                db_url,
                pool_pre_ping=True,
                echo=False
            )
            self.metadata = MetaData()
            self.metadata.reflect(bind=self.sql_engine)
        return self.sql_engine

    def get_table_names(self) -> list[str]:
        """데이터베이스의 모든 테이블 이름 조회"""
        engine = self.connect_sql()
        inspector = inspect(engine)
        return inspector.get_table_names()

    def get_table_info(self, table_name: str) -> dict:
        """특정 테이블의 스키마 정보 조회"""
        engine = self.connect_sql()
        inspector = inspect(engine)

        columns = inspector.get_columns(table_name)
        pk = inspector.get_pk_constraint(table_name)

        return {
            "table_name": table_name,
            "columns": columns,
            "primary_key": pk
        }


# 싱글톤 데이터베이스 연결 인스턴스
db = DatabaseConnection()
