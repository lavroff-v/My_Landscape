import os
from flask import (Blueprint, render_template, session, redirect, url_for,
                   flash, request,)
import uuid
#from werkzeug.utils import secure_filename
from flask import current_app # чтобы достать путь к папке загрузок
from repositories.products import (get_all_products,
                                   add_product_to_db,
                                   get_product_by_id,
                                   update_product_in_db,
                                   delete_product_from_db,
                                   )
from repositories.categories import (get_all_categories,
                                     get_parent_category_ids,
                                     add_category_to_db,
                                     get_category_by_id,
                                     update_category_in_db,
                                     delete_category_from_db,
                                     get_default_category_id,
                                     )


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
        if raw_cat_id:
            category_id = int(raw_cat_id)
        else:
            category_id = get_default_category_id()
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


@admin.route('/categories')
def categories_list():
    all_categories = get_all_categories()
    return render_template(
        'admin/categories.html',
        categories=all_categories
    )


@admin.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        icon = request.form.get('icon', '').strip()
        parent_id = request.form.get('parent_id')

        if not name:
            flash('Название категории обязательно', 'danger')
            return redirect(url_for('admin.add_category'))

        parent_id = int(parent_id) if parent_id else None
        add_category_to_db(name, parent_id, icon or None)
        flash('Категория добавлена!', 'success')
        return redirect(url_for('admin.categories_list'))

    all_categories = get_all_categories()
    return render_template(
        'admin/add_category.html',
        categories=all_categories
    )


@admin.route('/categories/edit/<int:category_id>',
             methods=['GET', 'POST'])
def edit_category(category_id):
    category = get_category_by_id(category_id)
    if not category:
        flash('Категория не найдена', 'danger')
        return redirect(url_for('admin.categories_list'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        icon = request.form.get('icon', '').strip()
        raw_parent = request.form.get('parent_id')
        parent_id = int(raw_parent) if raw_parent else None

        if not name:
            flash('Название обязательно', 'danger')
            return redirect(
                url_for('admin.edit_category',
                        category_id=category_id)
            )

        update_category_in_db(
            category_id, name, parent_id, icon or None
        )
        flash('Категория обновлена!', 'success')
        return redirect(url_for('admin.categories_list'))

    all_categories = get_all_categories()
    return render_template(
        'admin/edit_category.html',
        category=category,
        categories=all_categories,
    )


@admin.route('/categories/delete/<int:category_id>',
             methods=['POST'])
def delete_category(category_id):
    delete_category_from_db(category_id)
    flash('Категория удалена!', 'success')
    return redirect(url_for('admin.categories_list'))


@admin.route('/products/edit/<int:product_id>',
             methods=['GET', 'POST'])
def edit_product(product_id):
    product = get_product_by_id(product_id)
    if not product:
        flash('Товар не найден', 'danger')
        return redirect(url_for('admin.products_list'))

    if request.method == 'POST':
        name = request.form.get('name')
        brand = request.form.get('brand')
        raw_cat_id = request.form.get('category_id')
        if raw_cat_id:
            category_id = int(raw_cat_id)
        else:
            category_id = get_default_category_id()

        description = request.form.get('description')
        price = request.form.get('price')
        quantity = request.form.get('quantity')
        unit = request.form.get('unit')

        image = request.files.get('image')
        image_url = None
        if image and image.filename != '':
            _, ext = os.path.splitext(image.filename)
            filename = f"{uuid.uuid4().hex}{ext.lower()}"
            filepath = os.path.join(
                current_app.root_path, 'static',
                'uploads', filename
            )
            image.save(filepath)
            image_url = filename

        update_product_in_db(
            product_id=product_id, name=name, brand=brand,
            category_id=category_id, description=description,
            price=price, quantity=quantity, unit=unit,
            image_url=image_url,
        )
        flash('Товар обновлён!', 'success')
        return redirect(url_for('admin.products_list'))

    categories = get_all_categories()
    parent_ids = get_parent_category_ids()
    return render_template(
        'admin/edit_product.html',
        product=product,
        categories=categories,
        parent_ids=parent_ids,
    )


@admin.route('/products/delete/<int:product_id>',
             methods=['POST'])
def delete_product(product_id):
    delete_product_from_db(product_id)
    flash('Товар удалён!', 'success')
    return redirect(url_for('admin.products_list'))