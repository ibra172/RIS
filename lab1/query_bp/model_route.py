from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

import psycopg2
from flask import current_app

from database.select import select_list


@dataclass
class QueryResponse:
    result: list
    error_message: str
    status: bool


def read_category(user_dict):
    value = user_dict.get('prod_category', '').strip()
    if not value:
        raise ValueError('Введите номер категории.')
    try:
        category = int(value)
    except ValueError:
        raise ValueError('Номер категории должен быть целым числом.')
    if not 1 <= category <= 2147483647:
        raise ValueError('Номер категории должен быть от 1 до 2147483647.')
    return category


def read_price(user_dict, name, title):
    value = user_dict.get(name, '').strip()
    if not value:
        raise ValueError(f'Заполните поле «{title}».')
    try:
        price = Decimal(value.replace(',', '.'))
    except InvalidOperation:
        raise ValueError(f'В поле «{title}» введите число.')
    if not price.is_finite() or price < 0 or price > Decimal('99999999.99'):
        raise ValueError(f'Поле «{title}»: допустима цена от 0 до 99999999.99.')
    if price != price.quantize(Decimal('0.01')):
        raise ValueError(f'Поле «{title}»: укажите не более двух знаков после запятой.')
    return price


def execute_query(sql_provider, sql_name, user_list):
    sql = sql_provider.get(sql_name)
    try:
        result = select_list(sql, user_list)
    except psycopg2.Error:
        current_app.logger.exception('Ошибка выполнения запроса %s', sql_name)
        return QueryResponse([], 'Не удалось выполнить запрос к базе данных. Попробуйте позже.', False)
    if not result:
        return QueryResponse([], 'По заданным параметрам товары не найдены.', False)
    return QueryResponse(result, '', True)


def model_category(user_dict, sql_provider):
    try:
        category = read_category(user_dict)
    except ValueError as error:
        return QueryResponse([], str(error), False)
    return execute_query(sql_provider, 'product_category.sql', [category])


def model_price(user_dict, sql_provider):
    try:
        min_price = read_price(user_dict, 'min_price', 'Минимальная цена')
        max_price = read_price(user_dict, 'max_price', 'Максимальная цена')
        if min_price > max_price:
            raise ValueError('Минимальная цена не должна превышать максимальную.')
    except ValueError as error:
        return QueryResponse([], str(error), False)
    return execute_query(sql_provider, 'product_price.sql', [min_price, max_price])


def model_category_price(user_dict, sql_provider):
    try:
        category = read_category(user_dict)
        max_price = read_price(user_dict, 'max_price', 'Максимальная цена')
    except ValueError as error:
        return QueryResponse([], str(error), False)
    return execute_query(sql_provider, 'product_category_price.sql', [category, max_price])
