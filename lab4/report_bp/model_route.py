import json

from flask import current_app
from psycopg2 import Error
from redis import Redis
from redis.exceptions import RedisError

from database.DBcm import DBContextManager
from database.select import select_list


def create_report(report, provider, month, year):
    try:
        with DBContextManager(current_app.config['db_config']) as cursor:
            cursor.execute(provider.get(report['create_sql']), (month, year))
            message, = cursor.fetchone()
    except Error:
        current_app.logger.exception('Не удалось создать отчёт')
        return 'Не удалось создать отчёт. Проверьте подключение и подготовку базы.'
    return message


def view_report(report_id, report, provider, month, year):
    key = f'lab4:reports:v1:{report_id}:{year:04d}-{month:02d}'
    cache = Redis(host=current_app.config['REDIS_HOST'], socket_connect_timeout=1, socket_timeout=1)
    try:
        try:
            saved = cache.get(key)
            if saved is not None:
                return json.loads(saved), 'Redis'
        except (RedisError, ValueError):
            pass
        rows = select_list(provider.get(report['view_sql']), [month, year])
        if rows:
            try:
                cache.set(key, json.dumps(rows, ensure_ascii=False), ex=300)
            except RedisError:
                pass
        return rows, 'PostgreSQL'
    finally:
        cache.close()
