from flask import Flask, render_template

app = Flask(__name__)  # экземпляр класса Flask

@app.route("/")  # стандартный декоратор для связи URL с функцией
def hello():
    return render_template("hello.html")

@app.route("/visitor/<name>")
def hello_visitor(name):
    return render_template("hello_visitor.html", visitor=name)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001)

