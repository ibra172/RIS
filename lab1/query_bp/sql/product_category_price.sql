SELECT prod_name, prod_measure, prod_price
FROM product
WHERE prod_category = %s AND prod_price <= %s
ORDER BY prod_price, prod_name, prod_id;
