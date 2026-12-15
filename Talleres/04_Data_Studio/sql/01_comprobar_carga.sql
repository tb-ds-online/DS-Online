-- Cuántas filas tiene cada tabla. Tiene que coincidir con la columna «esperadas».
SELECT 'categories' AS tabla, COUNT(*) AS filas, 7 AS esperadas FROM `shoppy.categories`
UNION ALL SELECT 'customers', COUNT(*), 600 FROM `shoppy.customers`
UNION ALL SELECT 'orders', COUNT(*), 7000 FROM `shoppy.orders`
UNION ALL SELECT 'order_items', COUNT(*), 11631 FROM `shoppy.order_items`
UNION ALL SELECT 'payments', COUNT(*), 7000 FROM `shoppy.payments`
UNION ALL SELECT 'products', COUNT(*), 175 FROM `shoppy.products`
UNION ALL SELECT 'reviews', COUNT(*), 2899 FROM `shoppy.reviews`
UNION ALL SELECT 'objetivos', COUNT(*), 126 FROM `shoppy.objetivos`
ORDER BY tabla;
