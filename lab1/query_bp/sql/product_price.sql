SELECT prod_name, prod_measure, prod_price
FROM product
WHERE prod_price BETWEEN %s AND %s
ORDER BY prod_price, prod_name, prod_id;
