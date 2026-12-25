import psycopg2
from psycopg2 import extras
from repositories.db import get_db_connection


def get_all_products(category_id=None, sort='popular', search_q=''):
    """Возвращает товары с названием категории (LEFT JOIN)."""
    base_query = """
        SELECT
            p.id, p.name, p.brand, p.description,
            p.price, p.image_url, p.quantity,
            p.unit, p.is_available, p.category_id,
            c.name AS category_name,
            c.parent_id
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor(
                cursor_factory=extras.RealDictCursor
            ) as cursor:

                if sort == 'price_asc':
                    order = "ORDER BY p.price ASC;"
                elif sort == 'price_desc':
                    order = "ORDER BY p.price DESC;"
                else:
                    order = "ORDER BY p.id DESC;"

                conditions = []
                params = []

                if category_id:
                    conditions.append("""
                                        (p.category_id = %s
                                         OR p.category_id IN (
                                             SELECT id FROM categories
                                             WHERE parent_id = %s
                                         ))
                                    """)
                    params.extend([category_id, category_id])

                if search_q:
                    conditions.append("p.name ILIKE %s")
                    params.append(f"%{search_q}%")

                where = (" WHERE " + " AND ".join(conditions)
                         if conditions else "")

                query = base_query + where + " " + order
                cursor.execute(query, params)
                return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении товаров: {e}")
        return []


def add_product_to_db(name, brand, category_id, description, price, quantity,
                      unit, image_url=None):
    """Добавляет новый товар в базу данных с привязкой к category_id."""
    query = """
        INSERT INTO products (name, brand, category_id, description, price, 
        quantity, unit, image_url)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """
    params = (
        name, brand, category_id, description,
        price, quantity, unit, image_url
    )
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                new_id = cursor.fetchone()[0]
                conn.commit() # Фиксируем изменения в БД
                return new_id
    except Exception as e:
        print(f"Ошибка при добавлении товара: {e}")
        return None


def get_product_by_id(product_id):
    """Возвращает один товар по его ID с названием категории."""
    query = """
        SELECT
            p.id, p.name, p.brand, p.description,
            p.price, p.image_url, p.quantity,
            p.unit, p.is_available, p.category_id,
            c.name AS category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = %s;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor(
                cursor_factory=extras.RealDictCursor
            ) as cursor:
                cursor.execute(query, (product_id,))
                return cursor.fetchone()
    except Exception as e:
        print(f"Ошибка при получении товара: {e}")
        return None


def update_product_in_db(product_id, name, brand, category_id,
                         description, price, quantity, unit,
                         image_url=None, is_available=True):
    """Обновляет данные товара в БД."""
    query = """
        UPDATE products
        SET name = %s, brand = %s, category_id = %s,
            description = %s, price = %s, quantity = %s,
            unit = %s, image_url = COALESCE(%s, image_url),
            is_available = %s
        WHERE id = %s;
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (
                    name, brand, category_id, description,
                    price, quantity, unit, image_url,
                    is_available, product_id,
                ))
                conn.commit()
    except Exception as e:
        print(f"Ошибка при обновлении товара: {e}")


def delete_product_from_db(product_id):
    """Удаляет товар из БД по его ID."""
    query = "DELETE FROM products WHERE id = %s;"
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (product_id,))
                conn.commit()
    except Exception as e:
        print(f"Ошибка при удалении товара: {e}")


if __name__ == "__main__":

    print(get_all_products(8))
    pass