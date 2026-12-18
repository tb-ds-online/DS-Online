# 03 - Nivel Avanzado

La pregunta ya no se responde con una sola tabla. Juntáis **dos fuentes o más**, al menos una con scraping o API, las guardáis en una base de datos y hacéis parte del análisis con SQL.

## Para quién

Para grupos que resolvieron bien el TC de SQL y pueden dedicarle tiempo en enero.

## De dónde salen los datos

De dos sitios distintos que comparten algo por lo que unirlos: una fecha, un código postal, un municipio, un país. **Comprobad que esa unión es posible antes de enviar el tema.**

## Qué se añade

Todo lo de intermedio y, además:

1. **Una base de datos** en `data/processed/`, en SQLite, con una tabla por fuente, sus claves y sus tipos. El esquema va en `sql/01_esquema.sql`. Si preferís DuckDB, adelante.
2. **La unión, en SQL,** en `sql/02_union.sql`. Explicad qué tipo de `JOIN` usáis y por qué.
3. **El cuadre:** cuántas filas había en cada tabla, cuántas quedan después de unirlas y qué pasa con las que no encuentran pareja.
4. **Al menos tres consultas de análisis** en `sql/03_consultas.sql` que sirvan para vuestras hipótesis.
5. **Comprobaciones entre tablas:** por ejemplo, que no queden claves sin pareja o que la unión no duplique filas.
6. **Un dashboard de una página** en Power BI o Data Studio, con los datos ya unidos, que responda a vuestra pregunta. Un indicador arriba, dos o tres gráficos y un filtro. Para cargarlos, exportad la tabla unida a CSV. Poned el enlace o una captura en el README.

Power BI Desktop solo funciona en Windows. Si en el grupo hay Mac o Linux, Data Studio va en el navegador.

## Cuidado con la unión

Cuando las dos tablas repiten la clave, un `JOIN` multiplica filas y las sumas salen infladas sin dar ningún error. Comprobadlo siempre:

```sql
-- Si devuelve alguna fila, el JOIN va a duplicar datos
SELECT fecha, COUNT(*) AS veces
FROM tiempo
GROUP BY fecha
HAVING COUNT(*) > 1;
```

Y mirad también si las dos fuentes hablan de lo mismo: mismas fechas, mismas zonas, misma forma de medir.

## Un ejemplo de por dónde ir

**Pregunta:** ¿cuánto baja el uso de la bici pública cuando llueve? Le sirve a la empresa municipal para planificar el mantenimiento.

**Datos:** viajes publicados por el ayuntamiento y lluvia diaria de Open-Meteo, unidos por fecha.

**Una hipótesis:** la lluvia reduce más los viajes en fin de semana que en día laborable.

**Lo difícil:** los viajes vienen uno a uno y la lluvia, por día. Hay que decidir a qué nivel se unen.

## Dónde se suele fallar

* Elegir dos fuentes que no se pueden unir porque una va por barrios y la otra por código postal.
* Usar `INNER JOIN` sin mirar qué filas desaparecen.
* Concluir que una cosa causa la otra porque suben a la vez.
