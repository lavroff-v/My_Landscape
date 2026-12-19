import psycopg2
from db_config import Config


def get_db_connection():
    """Возвращает новое соединение с БД PostgreSQL."""
    return psycopg2.connect(**Config.DB_CONFIG)