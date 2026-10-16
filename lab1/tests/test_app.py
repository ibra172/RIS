from decimal import Decimal
from unittest.mock import MagicMock, patch

import psycopg2
import pytest

from lab1.app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    return app.test_client()


@pytest.mark.parametrize('url', [
    '/', '/exit', '/query/', '/query/category', '/query/price',
    '/query/category-price', '/static/style.css',
])
def test_pages(client, url):
    with patch('database.DBcm.connect') as connect:
        assert client.get(url).status_code == 200
        connect.assert_not_called()


@pytest.mark.parametrize('url, data, message', [
    ('category', {}, 'Введите номер категории'),
    ('category', {'prod_category': ' '}, 'Введите номер категории'),
    ('category', {'prod_category': 'abc'}, 'целым числом'),
    ('category', {'prod_category': '1 OR 1=1'}, 'целым числом'),
    ('category', {'prod_category': '1.5'}, 'целым числом'),
    ('category', {'prod_category': '0'}, 'от 1 до'),
    ('category', {'prod_category': '-1'}, 'от 1 до'),
    ('category', {'prod_category': '2147483648'}, 'от 1 до'),
    ('price', {}, 'Минимальная цена'),
    ('price', {'min_price': '90'}, 'Максимальная цена'),
    ('price', {'min_price': 'abc', 'max_price': '115'}, 'введите число'),
    ('price', {'min_price': '-1', 'max_price': '115'}, 'допустима цена'),
    ('price', {'min_price': 'NaN', 'max_price': '115'}, 'допустима цена'),
    ('price', {'min_price': 'Infinity', 'max_price': '115'}, 'допустима цена'),
    ('price', {'min_price': '100000000', 'max_price': '115'}, 'допустима цена'),
    ('price', {'min_price': '0.001', 'max_price': '115'}, 'двух знаков'),
    ('price', {'min_price': '130', 'max_price': '100'}, 'не должна превышать'),
    ('category-price', {'prod_category': '3'}, 'Максимальная цена'),
])
def test_invalid_parameters_do_not_connect(client, url, data, message):
    with patch('database.DBcm.connect') as connect:
        response = client.post('/query/' + url, data=data)
        assert response.status_code == 200
        assert message in response.get_data(as_text=True)
        connect.assert_not_called()


@pytest.mark.parametrize('url, data, parameters, rows, names, sql_fragment', [
    ('category', {'prod_category': '1'}, [1],
     [('Молоко', 'л', Decimal('89.90'))], ['Молоко', '89.90'], 'prod_category = %s'),
    ('price', {'min_price': '90', 'max_price': '115'}, [Decimal('90'), Decimal('115')],
     [('Сахар', 'кг', Decimal('95.00')), ('Макароны', 'кг', Decimal('110.00'))],
     ['Сахар', 'Макароны', '95.00', '110.00'], 'BETWEEN %s AND %s'),
    ('category-price', {'prod_category': '3', 'max_price': '130'}, [3, Decimal('130')],
     [('Яблоки', 'кг', Decimal('120.50'))], ['Яблоки', '120.50'], 'prod_price <= %s'),
    ('price', {'min_price': '89,90', 'max_price': '89.90'}, [Decimal('89.90'), Decimal('89.90')],
     [('Молоко', 'л', Decimal('89.90'))], ['Молоко'], 'BETWEEN %s AND %s'),
])
def test_query_uses_shared_database_modules(client, url, data, parameters, rows, names, sql_fragment):
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.fetchall.return_value = rows
    with patch('database.DBcm.connect', return_value=connection) as connect:
        response = client.post('/query/' + url, data=data)
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for name in names:
        assert name in html
    sql, actual_parameters = cursor.execute.call_args.args
    assert sql_fragment in sql
    assert actual_parameters == parameters
    connect.assert_called_once_with(**app.config['db_config'])
    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()
    assert 'Повторить запрос' in html


def test_empty_result(client):
    connection = MagicMock()
    connection.cursor.return_value.fetchall.return_value = []
    with patch('database.DBcm.connect', return_value=connection):
        response = client.post('/query/category-price', data={'prod_category': '3', 'max_price': '100'})
    assert 'товары не найдены' in response.get_data(as_text=True)


def test_connection_failure(client):
    with patch('database.DBcm.connect', side_effect=psycopg2.OperationalError('private details')):
        response = client.post('/query/category', data={'prod_category': '1'})
    html = response.get_data(as_text=True)
    assert 'Не удалось выполнить запрос' in html
    assert 'private details' not in html


def test_sql_failure_rolls_back_and_is_not_reported_as_empty(client):
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.execute.side_effect = psycopg2.ProgrammingError('private SQL details')
    with patch('database.DBcm.connect', return_value=connection):
        response = client.post('/query/category', data={'prod_category': '1'})
    html = response.get_data(as_text=True)
    assert 'Не удалось выполнить запрос' in html
    assert 'товары не найдены' not in html
    assert 'private SQL details' not in html
    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


def test_cursor_creation_failure_closes_connection(client):
    connection = MagicMock()
    connection.cursor.side_effect = psycopg2.InterfaceError('cursor unavailable')
    with patch('database.DBcm.connect', return_value=connection):
        response = client.post('/query/category', data={'prod_category': '1'})
    assert 'Не удалось выполнить запрос' in response.get_data(as_text=True)
    connection.close.assert_called_once()


def test_commit_failure_closes_resources(client):
    connection = MagicMock()
    connection.cursor.return_value.fetchall.return_value = [('Молоко', 'л', Decimal('89.90'))]
    connection.commit.side_effect = psycopg2.OperationalError('commit unavailable')
    with patch('database.DBcm.connect', return_value=connection):
        response = client.post('/query/category', data={'prod_category': '1'})
    assert 'Не удалось выполнить запрос' in response.get_data(as_text=True)
    connection.cursor.return_value.close.assert_called_once()
    connection.close.assert_called_once()
