from psycopg2 import extras
from repositories.db import get_db_connection


def get_all_categories():
    """Возвращает список всех категорий и подкатегорий из БД."""
    query = """
        SELECT id, name, parent_id
        FROM categories
        ORDER BY COALESCE(parent_id, id), parent_id NULLS FIRST, id;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor(
                cursor_factory=extras.RealDictCursor
            ) as cursor:
                cursor.execute(query)
                return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении категорий: {e}")
        return []


def get_root_categories():
    """Возвращает список ТОЛЬКО основных (родительских) категорий."""
    query = """
        SELECT id, name, parent_id
        FROM categories
        WHERE parent_id IS NULL
        ORDER BY id;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor(
                cursor_factory=extras.RealDictCursor
            ) as cursor:
                cursor.execute(query)
                return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении категорий: {e}")
        return []


def get_parent_category_ids():
    """Возвращает множество ID категорий, имеющих подкатегории."""
    query = """
        SELECT DISTINCT parent_id
        FROM categories
        WHERE parent_id IS NOT NULL;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
                return {row[0] for row in cursor.fetchall()}
    except Exception as e:
        print(f"Ошибка при получении родительских категорий: {e}")
        return set()


def get_subcategories(parent_id):
    """Возвращает подкатегории для указанной родительской категории."""
    query = "SELECT id, name FROM categories WHERE parent_id = %s ORDER BY id;"
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=extras.RealDictCursor) as cursor:
                cursor.execute(query, (parent_id,))
                return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении подкатегорий: {e}")
        return []


def get_category_by_id(category_id):
    """Возвращает категорию по её ID."""
    query = "SELECT id, name, parent_id FROM categories WHERE id = %s;"
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=extras.RealDictCursor) as cursor:
                cursor.execute(query, (category_id,))
                return cursor.fetchone()
    except Exception as e:
        print(f"Ошибка при получении категории: {e}")
        return None


if __name__ == "__main__":

    # print(get_all_categories())
    # print(get_parent_category_ids())
    pass