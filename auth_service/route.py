from os import environ
from pathlib import Path

from flask import Flask, jsonify, request
from psycopg2 import Error

from auth_service.database.select import select_list
from auth_service.database.sql_provider import SQLProvider

app = Flask(__name__)
app.config['db_config'] = {'dsn': environ['DATABASE_URL'], 'connect_timeout': 4}
provider = SQLProvider(Path(__file__).with_name('sql'))


@app.get('/find-user')
def find_user():
    credentials = request.authorization
    if not credentials or credentials.type != 'basic' or not credentials.username or not credentials.password:
        return jsonify(error='invalid_credentials'), 401
    try:
        rows = select_list(provider.get('internal_user.sql'), [credentials.username, credentials.password])
    except Error:
        return jsonify(error='database_unavailable'), 503
    if not rows:
        return jsonify(error='invalid_credentials'), 401
    user_id, user_group = rows[0]
    return jsonify(user_id=user_id, user_group=user_group)
