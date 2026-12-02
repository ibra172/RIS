from cache.cache_decor import fetch_from_cache
from flask import current_app
from database import sql_provider, select2, DBcm
from datetime import date


def model_show(provider):
    _sql = provider.get('all_items.sql')
    decorator = fetch_from_cache('items_cached', current_app.config['cache_config'])
    cache_select_dict = decorator(select_dict)
    items = cache_select_dict(_sql, {})
    return items

def save_order(provider):
    with DBcm.DBContextManager(current_app.config["db_config"]) as cursor:
        if cursor is None:
            return ValueError('Connect_error')
        u_id = 1
        order_date = date.today()
        _sql = provider.get('new_order.sql')
        cursor.execute(_sql, (u_id, order_date))
        order_id = cursor.fetchone()[0]
        session.pop('basket')
        return order_id