from os import path
from flask import Blueprint, render_template, request
from database.sql_provider import SQLProvider
from query_bp.model_route import model_route

blueprint_query = Blueprint('query_bp', __name__, template_folder='templates')
provider = SQLProvider(path.join(path.dirname(__file__), 'sql'))

@blueprint_query.route('/', methods=['GET'])
def request_handler():
    return render_template("input_category.html")

@blueprint_query.route('/', methods=['POST'])
def result_handler():
    res_info = model_route(request.form, provider)
    if res_info.status:
        prod_title = "Результаты из БД"
        return render_template("dynamic.html", prod_title=prod_title, products=res_info.result)
    else:
        return render_template("err_query.html", error_message=res_info.error_message)
