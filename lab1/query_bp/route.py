from os import path

from flask import Blueprint, render_template, request

from database.sql_provider import SQLProvider
from lab1.query_bp.model_route import model_category, model_price, model_category_price


blueprint_query = Blueprint('query_bp', __name__, template_folder='templates')
provider = SQLProvider(path.join(path.dirname(__file__), 'sql'))


@blueprint_query.route('/', methods=['GET'])
def query_menu():
    return render_template('query/menu.html')


@blueprint_query.route('/category', methods=['GET'])
def category_form():
    return render_template('query/input_category.html')


@blueprint_query.route('/category', methods=['POST'])
def category_result():
    res_info = model_category(request.form, provider)
    if res_info.status:
        return render_template('query/dynamic.html', products=res_info.result,
                               prod_title='Товары заданной категории', form_endpoint='query_bp.category_form')
    return render_template('query/error.html', error_message=res_info.error_message,
                           form_endpoint='query_bp.category_form')


@blueprint_query.route('/price', methods=['GET'])
def price_form():
    return render_template('query/input_price.html')


@blueprint_query.route('/price', methods=['POST'])
def price_result():
    res_info = model_price(request.form, provider)
    if res_info.status:
        return render_template('query/dynamic.html', products=res_info.result,
                               prod_title='Товары в диапазоне цен', form_endpoint='query_bp.price_form')
    return render_template('query/error.html', error_message=res_info.error_message,
                           form_endpoint='query_bp.price_form')


@blueprint_query.route('/category-price', methods=['GET'])
def category_price_form():
    return render_template('query/input_category_price.html')


@blueprint_query.route('/category-price', methods=['POST'])
def category_price_result():
    res_info = model_category_price(request.form, provider)
    if res_info.status:
        return render_template('query/dynamic.html', products=res_info.result,
                               prod_title='Товары категории не дороже заданной цены',
                               form_endpoint='query_bp.category_price_form')
    return render_template('query/error.html', error_message=res_info.error_message,
                           form_endpoint='query_bp.category_price_form')
