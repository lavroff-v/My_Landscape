from psycopg2 import extras
from repositories.db import get_db_connection


def get_all_categories():
    """Возвращает список всех категорий и подкатегорий из БД."""
    query = """
        SELECT id, name, parent_id, icon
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
        SELECT id, name, parent_id, icon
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
    query = """SELECT id, name, icon
             FROM categories 
             WHERE parent_id = %s 
             ORDER BY id;"""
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
    query = """
        SELECT id, name, parent_id, icon
             FROM categories 
             WHERE id = %s;
        """
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=extras.RealDictCursor) as cursor:
                cursor.execute(query, (category_id,))
                return cursor.fetchone()
    except Exception as e:
        print(f"Ошибка при получении категории: {e}")
        return None


def add_category_to_db(name, parent_id=None, icon=None):
    """Добавляет новую категорию в БД."""
    query = """
        INSERT INTO categories (name, parent_id, icon)
        VALUES (%s, %s, %s);
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (name, parent_id, icon))
                conn.commit()
    except Exception as e:
        print(f"Ошибка при добавлении категории: {e}")


def update_category_in_db(category_id, name, parent_id=None, icon=None):
    """Обновляет категорию в БД."""
    query = """
        UPDATE categories
        SET name = %s, parent_id = %s, icon = %s
        WHERE id = %s;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (name, parent_id, icon, category_id))
                conn.commit()
    except Exception as e:
        print(f"Ошибка при обновлении категории: {e}")


def delete_category_from_db(category_id):
    """Удаляет категорию и переносит её товары в 'Разное'."""
    query = "DELETE FROM categories WHERE id = %s;"
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (category_id,))
                conn.commit()

        default_id = get_default_category_id()
        if default_id:
            with get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "UPDATE products SET category_id = %s "
                        "WHERE category_id IS NULL;",
                        (default_id,),
                    )
                    conn.commit()
    except Exception as e:
        print(f"Ошибка при удалении категории: {e}")


def get_default_category_id():
    """Возвращает ID 'Разное' (создаёт её при отсутствии)."""
    query = """
        SELECT id FROM categories
        WHERE name = 'Разное' AND parent_id IS NULL
        LIMIT 1;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
                row = cursor.fetchone()
                if row:
                    return row[0]
                cursor.execute(
                    "INSERT INTO categories (name) "
                    "VALUES ('Разное') RETURNING id;"
                )
                new_id = cursor.fetchone()[0]
                conn.commit()
                return new_id
    except Exception as e:
        print(f"Ошибка при получении 'Разное': {e}")
        return None


if __name__ == "__main__":

    # print(get_all_categories())
    # print(get_parent_category_ids())
    pass