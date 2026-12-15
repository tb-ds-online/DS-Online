-- Ventas frente a objetivo por categoría y mes (enero 2025 a junio 2026).
CREATE OR REPLACE VIEW `shoppy.v_objetivos` AS
WITH ventas AS (
  SELECT categoria, DATE_TRUNC(fecha_pedido, MONTH) AS mes, SUM(importe) AS ventas
  FROM `shoppy.v_ventas`
  WHERE es_venta
  GROUP BY categoria, mes
)
SELECT
  cat.name AS categoria,
  obj.mes,
  obj.objetivo,
  ROUND(COALESCE(v.ventas, 0), 2) AS ventas
FROM `shoppy.objetivos` AS obj
JOIN `shoppy.categories` AS cat ON cat.category_id = obj.category_id
LEFT JOIN ventas AS v ON v.categoria = cat.name AND v.mes = obj.mes;
