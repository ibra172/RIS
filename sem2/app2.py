import json
import os
from flask import Flask, render_template, request
from database.select import select_list
from database.sql_provider import SQLProvider

app = Flask(__name__)
with open("../data/db_config_lab1.json") as f:
    app.config["db_config"] = json.load(f)
provider = SQLProvider(os.path.join(os.path.dirname(__file__), 'sql'))
# print("address=", os.path.dirname(__file__))

@app.route("/", methods=["POST"])
def query_index():
    prod_param = request.form.get("prod_category")
    _sql = provider.get('schedule.sql')
    result = select_list(_sql, prod_param)
    if result:
        print(result)
        prod_title = "Результаты из БД"
        template_name = "dynamic.html"
        return render_template(template_name,products=result,prod_title=prod_title)
    else:
        return "Результат не получен"

@app.route("/",methods=["GET"])
def get_param():
    return render_template("input_category.html")

if __name__ == "__main__":
    app.run(debug=True)
