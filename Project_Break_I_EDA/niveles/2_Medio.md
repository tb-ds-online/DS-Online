# 02 - Nivel Medio

El mismo EDA que en fácil, pero el dataset no existe hasta que lo construís, con **web scraping** o con una **API**.

## Para quién

Para quien se maneja con pandas y quiere practicar lo del Sprint 06 con algo propio.

## De dónde salen los datos

De una web o de una API pública. Apuntad a un mínimo de unas 500 filas y 6 columnas útiles.

## Qué se añade

1. **Un notebook `notebooks/00_obtencion.ipynb`** que consigue los datos y los guarda en `data/raw/` **tal como llegan**: el JSON o el HTML sin tocar, o una tabla sin limpiar si son muchas páginas.
2. **La fecha y la hora de la descarga** en la ficha del dato. Mañana esa web puede decir otra cosa.
3. **`01_limpieza.ipynb` lee de `data/raw/`**, nunca de internet. Así el proyecto se puede ejecutar aunque la web cambie o se caiga.

4. **Una función en `src/eda/funciones.py`** para la descarga, con `try/except`: si una petición falla, lo dice y sigue con la siguiente.
5. **Los datos limpios, también en SQLite**, en `data/processed/datos.db`. Responded al menos una hipótesis con SQL (`WHERE`, `GROUP BY`) y comprobad que sale lo mismo que en pandas.
6. **Los tres tipos de pareja del Sprint 07**, cada uno con su gráfico y su test:

| Pareja | Gráfico | Test |
|---|---|---|
| Categórica con categórica | Barras de porcentajes | χ² |
| Categórica con numérica | Boxplot por grupo | Mann-Whitney con dos grupos, ANOVA con tres o más |
| Numérica con numérica | Dispersión | Pearson |

7. **Un análisis de tres variables:** matriz de correlación o un gráfico con la tercera en el color.
8. **Una figura compuesta**, con `plt.subplots` y alguna anotación, que resuma vuestro hallazgo principal. Guardadla en `figuras/`.

Instalad lo que os haga falta con uv:

```bash
uv add requests beautifulsoup4
```

## Cómo empezar con una API

Probad con una petición pequeña, guardad la respuesta y solo después pedid el resto.

```python
import json

import requests

from eda.rutas import RAW

URL = "https://archive-api.open-meteo.com/v1/archive"
parametros = {
    "latitude": 40.42,
    "longitude": -3.70,
    "start_date": "2026-01-01",
    "end_date": "2026-01-31",
    "daily": "precipitation_sum,temperature_2m_mean",
    "timezone": "Europe/Madrid",
}

respuesta = requests.get(URL, params=parametros, timeout=30)
respuesta.raise_for_status()  # si algo ha ido mal, se para aquí

(RAW / "tiempo_madrid.json").write_text(
    json.dumps(respuesta.json(), ensure_ascii=False), encoding="utf-8"
)
```

## Si hacéis scraping

* Mirad `robots.txt` y las condiciones de uso de la web. Si no lo permiten, buscad otra.
* Si hay una API o una descarga, usadla: es más estable.
* Esperad un segundo o más entre peticiones con `time.sleep()`.
* Nada de páginas que piden iniciar sesión ni de datos de personas, aunque estén a la vista.
* Guardad cada página según la descargáis. Si falla en la número 80, no tendréis que empezar de cero.

## Las claves, fuera del repositorio

Si la API pide una clave, guardadla en un fichero `.env`, en la raíz del proyecto. El `.gitignore` de la plantilla ya evita que se suba.

```bash
uv add python-dotenv
```

```python
import os

from dotenv import load_dotenv

from eda.rutas import RAIZ

load_dotenv(RAIZ / ".env")
clave = os.environ["MI_CLAVE"]
```

Si una clave acaba en un commit, borrarla del fichero no basta: sigue en el historial. Anuladla y pedid otra.

## Un ejemplo de por dónde ir

**Pregunta:** ¿en qué mes conviene organizar un festival al aire libre en vuestra ciudad?

**Datos:** diez años de temperatura y lluvia diarias de Open-Meteo.

**Una hipótesis:** en septiembre hay menos días de lluvia que en mayo.

## Dónde se suele fallar

* Dejar la obtención para el final. **Si el 13 de enero no tenéis datos guardados, pasad a fácil.**
* Volver a pedir los datos en cada ejecución.
* No comprobar cuántas filas han llegado: muchas API devuelven solo la primera página.
