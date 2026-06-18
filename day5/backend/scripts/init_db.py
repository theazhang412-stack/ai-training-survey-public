import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.conninfo import conninfo_to_dict, make_conninfo


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS internship_history (
    id BIGSERIAL PRIMARY KEY,
    raw_text TEXT NOT NULL,
    ai_result TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

INSERT_TEST_DATA_SQL = """
INSERT INTO internship_history (raw_text, ai_result)
VALUES (%s, %s);
"""


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL 环境变量未配置。")

    connection_options = conninfo_to_dict(database_url)
    connection_options.setdefault("sslmode", "require")
    return make_conninfo(**connection_options)


def initialize_database() -> None:
    database_url = get_database_url()

    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_TABLE_SQL)
            cursor.execute(
                INSERT_TEST_DATA_SQL,
                (
                    "我在实习期间负责整理销售数据，并协助团队分析业务表现。",
                    "Analyzed sales data to identify business trends and support data-driven team decisions.",
                ),
            )

    print("PostgreSQL 表格创建并插入成功!")


if __name__ == "__main__":
    initialize_database()
