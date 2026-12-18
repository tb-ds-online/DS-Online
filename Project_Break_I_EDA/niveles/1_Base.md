# 01 - Nivel Base

Alguien ha recogido los datos por vosotros. Vuestro trabajo es entenderlos, limpiarlos y sacar una conclusión que se sostenga. Es el EDA completo, y los otros tres niveles parten de él y le suman extras.

## Para quién

Para quien quiere centrarse en analizar bien, sin pelearse con la obtención de datos. También para quien todavía va despacio con pandas.

## De dónde salen los datos

Un fichero descargado de Hugging Face, Kaggle, un portal de datos abiertos o similar. Para que dé juego, buscad:

* Una tabla, o varias partes de una misma tabla.
* Entre 1.000 y 100.000 filas. Es orientativo: con menos, los grupos se quedan pequeños, y con más, todo va más lento.
* Al menos 8 columnas útiles, con numéricas y categóricas.
* Un origen claro: quién lo publicó y cómo se recogió.

## Qué hacéis

Todo lo del enunciado común. La plantilla trae un ejemplo resuelto de cada paso, incluido un test: cambiad los datos y adaptadlo.

## Un ejemplo de por dónde ir

**Pregunta:** ¿qué tienen en común los alojamientos turísticos que más noches al año se ofrecen? Le sirve a un ayuntamiento para decidir dónde inspeccionar.

**Datos:** los anuncios de vuestra ciudad en Inside Airbnb.

**Una hipótesis:** quienes gestionan más de un alojamiento los ofrecen más noches al año que quienes solo tienen uno.

El fichero trae el nombre de quien publica cada anuncio: quitad esa columna antes de subirlo.

Usadlo como referencia y buscad un tema vuestro.

## Señales de que un dataset no sirve

* No hay forma de saber de dónde ha salido.
* No tiene ni un nulo y todas las categorías tienen el mismo número de filas: probablemente es sintético.
* Ya hay cien notebooks publicados con la misma pregunta.

## Dónde se suele fallar

* Empezar por los gráficos, sin pregunta.
* Hacer un gráfico de cada columna. Elegid las que ayudan a responder.
* Borrar los outliers porque sí. Primero averiguad si son errores.
