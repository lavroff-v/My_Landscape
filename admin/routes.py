from flask import (Blueprint, render_template, session, redirect, url_for,
                   flash, request)
from repositories.products import (get_all_products, add_product_to_db)
import os
import uuid
#from werkzeug.utils import secure_filename
from flask import current_app # чтобы достать путь к папке загрузок
from repositories.categories import (get_all_categories, get_parent_category_ids)


admin = Blueprint('admin', __name__)


@admin.before_request       # Перед запросом
def check_admin_access():     # Проверить доступ админа
    """Срабатывает автоматически перед ЛЮБЫМ маршрутом внутри Blueprint admin."""
    if session.get('role') != 'admin':
        flash("Доступ запрещен. Требуются права администратора. Ха-ха",
              "danger")
        return redirect(url_for('auth.login'))


@admin.route('/')
def dashboard():
    # # Проверяем, что пользователь вошел и его роль — 'admin'
    # if session.get('role') != 'admin':
    #     flash("Доступ запрещен. Требуются права администратора.", "danger")
    #     return redirect(url_for('auth.login'))

    return render_template('admin/dashboard.html')


@admin.route('/statistics')
def statistics():
    # Пока просто рендерим шаблон (он у вас уже есть в папке admin)
    return render_template('admin/statistics.html')


@admin.route('/products')
def products_list():
    all_products = get_all_products()
    # Пока просто рендерим шаблон (он у вас уже есть в папке admin)
    return render_template('admin/products.html', products=all_products)


@admin.route('/orders')
def orders():
    # Пока просто рендерим шаблон (он у вас уже есть в папке admin)
    return render_template('admin/orders.html')


@admin.route('/customers')
def customers():
    # Пока просто рендерим шаблон (он у вас уже есть в папке admin)
    return render_template('admin/customers.html')


@admin.route('/staff')
def staff():
    # Пока просто рендерим шаблон (он у вас уже есть в папке admin)
    return render_template('admin/staff.html')


@admin.route('/add_product', methods=['GET', 'POST'])
def add_product_route():
    if request.method == 'POST':
        # 1. Получаем данные из формы
        name = request.form.get('name')
        brand = request.form.get('brand')
        # category = request.form.get('category')
        raw_cat_id = request.form.get('category_id')
        category_id = int(raw_cat_id) if raw_cat_id else None
        description = request.form.get('description')
        price = request.form.get('price')
        quantity = request.form.get('quantity')
        unit = request.form.get('unit')

        # 2. Обрабатываем картинку
        image = request.files.get('image')
        image_url = None

        if image and image.filename != '':
            _, ext = os.path.splitext(image.filename)
            filename = f"{uuid.uuid4().hex}{ext.lower()}"
            filepath = os.path.join(current_app.root_path, 'static', 'uploads',
                                    filename)
            image.save(filepath)
            image_url = filename

        # 3. Вызываем функцию из репозитория!
        add_product_to_db(
            name=name, brand=brand, category_id=category_id,
            description=description,
            price=price, quantity=quantity, unit=unit, image_url=image_url
        )

        flash('Товар успешно добавлен!', 'success')
        return redirect(url_for('admin.products_list'))

    # return render_template('admin/add_product.html')
    categories = get_all_categories()
    parent_ids = get_parent_category_ids()
    return render_template(
        'admin/add_product.html',
        categories=categories,
        parent_ids = parent_ids
    )


#     *****  СТАРАЯ АДМИНКА  *****
# @admin.before_request
# def restrict_admin_access():
#     # Проверяем роль перед выполнением любого запроса в админке
#     if session.get('role') != 'admin':
#         flash("Доступ запрещен! Требуются права администратора.", "danger")
#         return redirect(url_for('auth.login'))
#
#
# @admin.route('/dashboard')
# def dashboard():
#     # Теперь здесь только чистая логика страницы
#     return render_template('admin/dashboard.html')

# @admin.route('/products')
# def products_list():
#     # Пока у нас нет функции получения всех товаров из БД,
#     # передаем пустой список, чтобы страница просто открылась.
#     products = []
#     return render_template('admin/products.html', products=products)

# @admin.route('/products/add', methods=['GET', 'POST'])
# def add_product_route():
#     if request.method == 'POST':
#         # Здесь мы будем забирать данные из полей формы
#         name = request.form.get('name')
#         brand = request.form.get('brand')
#         category = request.form.get('category')
#         description = request.form.get('description')
#         price = request.form.get('price')
#         quantity = request.form.get('quantity')
#         unit = request.form.get('unit')
#
#         # Работа с фото
#         file = request.files.get('image')
#         if file and file.filename != '':
#             # Делаем имя файла безопасным (убираем лишние точки, пробелы и т.д.)
#             filename = secure_filename(file.filename)
#             # Формируем путь для сохранения: static/uploads/имя_файла
#             file_path = os.path.join(current_app.config['UPLOAD_FOLDER'],
#                                      filename)
#             # Сохраняем файл на диск
#             file.save(file_path)
#             # В базу записываем только имя файла
#             image_url = filename
#         else:
#             # Если фото не выбрали — ставим заглушку
#             image_url = "default.jpg"
#
#         # Вызываем нашу функцию из db_scripts
#         result = add_product(name, brand, category, description, price,
#                              image_url, quantity, unit)
#
#         if result:
#             flash(f"Товар '{name}' успешно добавлен!", "success")
#             return redirect(url_for('admin.products_list'))
#         else:
#             flash("Ошибка при добавлении товара в базу.", "danger")
#
#     return render_template('admin/add_product.html')


# @admin.route('/logout')
# def logout():
#     session.pop('is_admin', None)
#     flash('Вы вышли из админки', 'info')
#     return redirect(url_for('client.index'))