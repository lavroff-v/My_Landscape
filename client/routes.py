from flask import Blueprint, render_template, request, session, redirect, url_for
from repositories.products import get_all_products, get_product_by_id
from repositories.categories import ( get_root_categories, get_subcategories,
                                      get_category_by_id)


# Создаем Blueprint для клиента
client = Blueprint('client', __name__)

# ** begin **  ** begin **  ** begin ** test-session

@client.route('/test-session', methods=['GET', 'POST'])
def test_session():
    # Если пользователь отправил форму (нажал кнопку)
    if request.method == 'POST':
        # Берем имя из поля формы и записываем в сессию
        session['user_id'] = 1  # Любое число для проверки условия if
        session['user_name'] = request.form.get('username')
        return redirect(url_for('client.index'))

    # Достаем имя из сессии (если его там еще нет, вернется None)
    name = session.get('guest_name')
    return render_template('client/test_session.html', name=name)

# **  end  **  **  end  **  **  end  **
# Главная страница (Лендинг: о магазине, акции, контакты)
@client.route('/')
def index():
    # Достаем имя из сессии на главной странице
    name = session.get('guest_name')
    # Передаем его в шаблон index.html
    return render_template('client/index.html', name=name)


#   *** @client.route('/catalog') С КАТЕГОРИЯМИ ***
@client.route('/catalog')
def catalog():
    # Получаем параметр 'category_id' из адресной строки (если его нет, будет None)
    category_id = request.args.get('category_id', type=int)

    # Получаем параметр 'q'
    search_q = request.args.get('q', '').strip()

    # Получаем параметр 'sort'
    sort = request.args.get('sort', 'popular')

    # Передаем категорию в функцию получения товаров
    products = get_all_products(category_id=category_id, sort=sort, search_q=search_q)

    categories = get_root_categories()

    subcategories = []
    if category_id:
        subcategories = get_subcategories(category_id)

    category = None
    if category_id:
        category = get_category_by_id(category_id)

    # Передаем текущую категорию в шаблон, чтобы можно было подсветить активную кнопку
    return render_template(
        'client/catalog.html',
        products=products,
        categories=categories,
        current_category=category_id,
        subcategories=subcategories,
        category=category,
        sort=sort
    )


@client.route('/product/<int:product_id>')
def product_detail(product_id):
    product = get_product_by_id(product_id)
    if not product:
        return "Товар не найден", 404
    return render_template(
        'client/product_detail.html',
        product=product
    )


@client.route('/gallery')
def gallery():
#    return 'Страница "Галерея" пока в разработке'
    return render_template('client/gallery.html')


@client.route('/contacts')
def contacts():
#    return 'Страница ** "Контакты" ** пока в разработке'
    return render_template('client/contacts.html')


@client.route('/graph')
def graph():
#    return 'Страница ** "Контакты" ** пока в разработке'
    return render_template('client/graph.html')


if __name__ == "__main__":

    print(catalog())
    pass