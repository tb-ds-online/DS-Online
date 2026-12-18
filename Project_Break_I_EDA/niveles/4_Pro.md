# 04 -  Nivel PRO 

En una empresa es lo habitual: dos informes dan cifras distintas de lo mismo y alguien tiene que explicar por qué. Aquí ese alguien sois vosotros. Además, el proceso tiene que poder repetirse el mes que viene sin hacerlo a mano.

## Para quién

Para grupos que van sobrados con el nivel avanzado. Lo complicado aquí es el criterio, no la cantidad de código.

## De dónde salen los datos

De **dos fuentes que miden lo mismo, o casi, y no coinciden**. Al menos una llega por API o scraping.

## Qué se añade

Todo lo de avanzado y, además:

1. **Las dos cifras, enfrentadas.** Cuánto se diferencian y si esa diferencia es estable o cambia con el tiempo, la zona o el grupo.
2. **El porqué.** Buscad en la metodología de cada fuente: a quién cuentan, cuándo y cómo. Demostrad con datos al menos una de las causas.
3. **Dos definiciones de vuestra métrica** y qué cambia en la conclusión según cuál se use. Elegid una y defendedla.
4. **Un script `src/eda/actualizar.py`**, que se lanza con `uv run python -m eda.actualizar`. Descarga los datos, los guarda en `data/raw/` con la fecha en el nombre, ejecuta las comprobaciones y actualiza la base de datos. Si una comprobación falla, se detiene y lo dice.
5. **Prueba de que se puede repetir:** ejecutadlo dos veces seguidas. No puede duplicar filas.
6. **Los datos en BigQuery**, en el Sandbox, como en el TC de SQL: las tablas cargadas y una vista que enfrente las dos cifras. Antes de ejecutar una consulta, mirad cuántos MB va a leer.
7. **El dashboard, conectado a esa vista**, con un selector para ver la métrica según cada definición.

## Un ejemplo de por dónde ir

**Pregunta:** ¿cuántas personas en paro hay en España? Depende de a quién preguntéis.

**Datos:** la Encuesta de Población Activa, en la API del INE, y el paro registrado que publica el SEPE. La primera es una encuesta trimestral a hogares. El segundo sale cada mes del registro de las oficinas de empleo, que deja fuera a algunos grupos de demandantes.

**Para decidir:** ¿cuál usaríais para repartir un presupuesto entre provincias? ¿Cambiaría el reparto con la otra?

El propio INE publica [un estudio que compara las dos](https://ine.es/daco/daco42/daco4211/compa_paro_2023.pdf), así que, si elegís este tema, tenéis que aportar algo que no esté ahí.

Otras parejas posibles: anuncios de Inside Airbnb y licencias de vivienda turística de vuestro ayuntamiento, o la contaminación medida por las estaciones y la que estima un modelo.

## Si os sobra tiempo

Son sugerencias y no cuentan para la nota:

* Guardar los datos en Parquet y consultarlos con DuckDB antes de subirlos a BigQuery.
* Particionar la tabla por fecha y comparar cuánto lee la misma consulta.

## Dónde se suele fallar

* Dar por buena una fuente y tratar la otra como un error. Normalmente las dos están bien y miden cosas distintas.
* Dedicar la primera semana al script, a BigQuery y al dashboard, y quedarse sin tiempo para el análisis. El orden es al revés: primero la discrepancia, con los datos en local.
* Comparar un dato mensual con uno trimestral sin decir cómo los habéis igualado.
