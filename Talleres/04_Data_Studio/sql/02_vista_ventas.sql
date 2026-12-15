-- Una fila por línea de pedido, con todo lo que necesita el informe ya unido.
CREATE OR REPLACE VIEW `shoppy.v_ventas` AS
SELECT
  oi.order_item_id,
  o.order_id,
  DATE(o.order_date) AS fecha_pedido,
  o.status AS estado,
  o.status IN ('delivered', 'shipped', 'confirmed') AS es_venta,
  o.shipping_country AS pais,
  CASE o.shipping_country
    WHEN 'España' THEN 'ES' WHEN 'Alemania' THEN 'DE' WHEN 'Francia' THEN 'FR'
    WHEN 'Portugal' THEN 'PT' WHEN 'Italia' THEN 'IT' WHEN 'Países Bajos' THEN 'NL'
  END AS pais_iso,
  o.shipping_city AS ciudad,
  c.acquisition_channel AS canal_captacion,
  cat.name AS categoria,
  p.brand AS marca,
  p.name AS producto,
  oi.quantity AS unidades,
  oi.unit_price AS precio_unitario,
  oi.discount AS descuento,
  ROUND(oi.quantity * oi.unit_price * (1 - oi.discount), 2) AS importe,
  ROUND(oi.quantity * p.cost, 2) AS coste
FROM `shoppy.order_items` AS oi
JOIN `shoppy.orders` AS o ON o.order_id = oi.order_id
JOIN `shoppy.customers` AS c ON c.customer_id = o.customer_id
JOIN `shoppy.products` AS p ON p.product_id = oi.product_id
JOIN `shoppy.categories` AS cat ON cat.category_id = p.category_id;
