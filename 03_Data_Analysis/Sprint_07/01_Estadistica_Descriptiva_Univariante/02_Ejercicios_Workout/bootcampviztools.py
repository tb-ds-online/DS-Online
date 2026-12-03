"""
bootcampviztools: funciones de visualización para el análisis univariante, bivariante y multivariante.

Versión 2026 (diciembre de 2026). Unifica las cinco versiones que había en los Sprints 07 y 08 y
mantiene los nombres y argumentos que usan sus notebooks.

Novedades respecto a las versiones anteriores:
- Todas las funciones aceptan `mostrar` (por defecto True). Con `mostrar=False` no muestran la figura
  y la devuelven, para poder cambiar títulos, guardarla con `fig.savefig(...)` o combinarla.
  Las que pintan un único gráfico aceptan también `ax`, para dibujar dentro de un subplot.
- Paleta apta para daltonismo y un solo color cuando el color no codifica nada.
- Frecuencias relativas en porcentaje y números con formato español (1.234,5).
- Categórica-categórica: si la segunda variable tiene muchas categorías, pinta un heatmap en lugar de
  barras ilegibles (`tipo="auto"`).
- Histogramas por categoría con los mismos intervalos y en densidad, para que sean comparables aunque
  los grupos tengan tamaños distintos.
- Burbujas con el área proporcional al valor, transparencia y leyenda de tamaños.

Compatibilidad: `plot_categorical_relationship_fin` es un alias de `plot_categorical_relationship`;
`plot_grouped_boxplots` acepta `group_size` y `size_group`.
"""

import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter, PercentFormatter

COLOR = "#1F4E79"          # color único cuando el color no codifica ninguna variable
PALETA = "colorblind"      # paleta categórica apta para daltonismo
MAX_CATEGORIAS_BARRAS = 6  # a partir de aquí, categórica-categórica se pinta como heatmap


# ---------------------------------------------------------------------------
# Utilidades privadas
# ---------------------------------------------------------------------------

def _split_in_chunks(items: list, chunk_size: int) -> list[list]:
    """Divide una lista en sublistas de tamaño máximo chunk_size."""
    return [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]


def _num(valor: float, decimales: int = 2) -> str:
    """Formatea un número al estilo español: 1.234,56."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def _formato_eje_miles(ax, eje: str = "y") -> None:
    """Quita la notación científica (1e6) y usa separador de miles."""
    fmt = FuncFormatter(lambda v, _: _num(v, 0))
    (ax.yaxis if eje == "y" else ax.xaxis).set_major_formatter(fmt)


def _anota_barras(ax, porcentaje: bool = False, decimales: int = 2, dentro: bool = False) -> None:
    """Escribe el valor de cada barra (sin anotar barras vacías): encima o, con dentro=True, en su interior."""
    for contenedor in ax.containers:
        etiquetas = []
        for barra in contenedor:
            h = barra.get_height()
            if np.isnan(h) or h == 0:
                etiquetas.append("")
            elif porcentaje:
                etiquetas.append(f"{_num(h * 100, 1)} %")
            else:
                etiquetas.append(_num(h, decimales))
        if dentro:
            ax.bar_label(contenedor, labels=etiquetas, label_type="center", color="white", fontsize=10, fontweight="bold")
        else:
            ax.bar_label(contenedor, labels=etiquetas, padding=3, fontsize=9)


def _rotacion(etiquetas) -> int:
    """Gira las etiquetas del eje X solo si son muchas o largas."""
    etiquetas = [str(e) for e in etiquetas]
    largas = max((len(e) for e in etiquetas), default=0) > 10
    return 45 if (len(etiquetas) > 6 or largas) else 0


def _cierra(fig, mostrar: bool):
    """Muestra la figura (y devuelve None) o la devuelve sin mostrarla."""
    if mostrar:
        plt.show()
        return None
    return fig


def _sufijo(idx: int, total: int) -> str:
    return f" (grupo {idx + 1} de {total})" if total > 1 else ""


# ---------------------------------------------------------------------------
# Univariante
# ---------------------------------------------------------------------------

def pinta_distribucion_categoricas(df, columnas_categoricas, relativa=False, mostrar_valores=False,
                                   giro=None, y_padding=0.15, mostrar=True):
    """
    Gráfico de barras con la frecuencia de cada columna categórica, ordenada de mayor a menor.

    Argumentos:
        df (pd.DataFrame): datos.
        columnas_categoricas (list): columnas a representar (dos gráficos por fila).
        relativa (bool): si es True, frecuencias relativas en porcentaje.
        mostrar_valores (bool): si es True, escribe el valor encima de cada barra.
        giro (int | None): rotación de las etiquetas del eje X; None para decidirla automáticamente.
        y_padding (float): margen extra sobre el máximo del eje Y para que quepan las etiquetas.
        mostrar (bool): si es False, devuelve la figura sin mostrarla.
    """
    if not columnas_categoricas:
        return None
    n_cols = len(columnas_categoricas)
    n_rows = math.ceil(n_cols / 2)
    fig, axes = plt.subplots(n_rows, 2, figsize=(14, 4.5 * n_rows))
    axes = np.atleast_1d(axes).flatten()

    for ax, col in zip(axes, columnas_categoricas):
        counts = df[col].value_counts()
        serie = counts / counts.sum() if relativa else counts
        ax.bar(serie.index.astype(str), serie.values, color=COLOR)
        ax.set_title(f"Distribución de {col}")
        ax.set_ylabel("Porcentaje" if relativa else "Frecuencia")
        ax.set_ylim(0, serie.max() * (1 + y_padding))
        if relativa:
            ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        else:
            _formato_eje_miles(ax)
        ax.tick_params(axis="x", rotation=_rotacion(serie.index) if giro is None else giro)
        ax.spines[["top", "right"]].set_visible(False)
        if mostrar_valores:
            _anota_barras(ax, porcentaje=relativa, decimales=0)

    for ax in axes[n_cols:]:
        ax.axis("off")
    fig.tight_layout()
    return _cierra(fig, mostrar)


def plot_combined_graphs(df, columns, whisker_width=1.5, bins=None, mostrar=True):
    """
    Para cada columna numérica, histograma con KDE y boxplot, uno al lado del otro.

    Argumentos:
        columns (list): columnas a representar; las no numéricas se ignoran con un aviso.
        whisker_width (float): longitud de los bigotes en múltiplos del IQR (1.5 es lo habitual).
        bins (int | None): número de intervalos del histograma; None para calcularlo automáticamente.
    """
    numericas = [c for c in columns if pd.api.types.is_numeric_dtype(df[c])]
    ignoradas = [c for c in columns if c not in numericas]
    if ignoradas:
        print(f"Columnas no numéricas ignoradas: {ignoradas}")
    if not numericas:
        return None

    fig, axes = plt.subplots(len(numericas), 2, figsize=(12, 4.5 * len(numericas)))
    axes = np.atleast_2d(axes)
    for i, column in enumerate(numericas):
        datos = df[column].dropna()
        sns.histplot(datos, kde=True, ax=axes[i, 0], bins="auto" if bins is None else bins, color=COLOR)
        axes[i, 0].axvline(datos.mean(), color="#C47A20", linestyle="--", linewidth=1.5, label=f"Media: {_num(datos.mean())}")
        axes[i, 0].axvline(datos.median(), color="black", linestyle=":", linewidth=1.5, label=f"Mediana: {_num(datos.median())}")
        axes[i, 0].legend(frameon=False)
        axes[i, 0].set_title(f"Histograma y KDE de {column}")
        axes[i, 0].set_ylabel("Frecuencia")
        sns.boxplot(x=datos, ax=axes[i, 1], whis=whisker_width, color="#A9C4DE")
        axes[i, 1].set_title(f"Boxplot de {column}")
        for ax in axes[i]:
            ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _cierra(fig, mostrar)


def plot_multiple_boxplots(df, columns, dim_matriz_visual=2, mostrar=True):
    """Boxplots de varias columnas numéricas, en una cuadrícula de dim_matriz_visual columnas."""
    numericas = [c for c in columns if pd.api.types.is_numeric_dtype(df[c])]
    if not numericas:
        return None
    n_rows = math.ceil(len(numericas) / dim_matriz_visual)
    fig, axes = plt.subplots(n_rows, dim_matriz_visual, figsize=(12, 4 * n_rows))
    axes = np.atleast_1d(axes).flatten()
    for ax, column in zip(axes, numericas):
        sns.boxplot(data=df, x=column, ax=ax, color="#A9C4DE")
        ax.set_title(column)
    for ax in axes[len(numericas):]:
        ax.axis("off")
    fig.tight_layout()
    return _cierra(fig, mostrar)


def mostrar_diagramas_violin(df, columnas_numericas, mostrar=True):
    """Un diagrama de violín por cada columna numérica, en una fila."""
    num_cols = len(columnas_numericas)
    fig, axes = plt.subplots(1, num_cols, figsize=(num_cols * 4, 4))
    for ax, col in zip(np.atleast_1d(axes), columnas_numericas):
        sns.violinplot(y=df[col], ax=ax, color="#A9C4DE", inner="quart")
        ax.set_title(col)
    fig.tight_layout()
    return _cierra(fig, mostrar)


# ---------------------------------------------------------------------------
# Categórica - categórica
# ---------------------------------------------------------------------------

def plot_categorical_relationship(df, cat_col1, cat_col2, relative_freq=False, show_values=False,
                                  size_group=5, y_padding=0.15, tipo="auto", mostrar=True):
    """
    Relación entre dos variables categóricas.

    Con relative_freq=True, se muestra la proporción de cada categoría de cat_col2 dentro de cada
    categoría de cat_col1 (cada grupo suma 100 %).

    tipo: "barras" (barras agrupadas, cat_col1 en el eje X y cat_col2 como color), "heatmap" (tabla de
    contingencia coloreada) o "auto" (heatmap si cat_col2 tiene más de 6 categorías, porque con tantos
    colores las barras son ilegibles). En barras, si cat_col1 tiene más de size_group categorías se
    reparten en varios gráficos con la misma escala.
    """
    tabla = pd.crosstab(df[cat_col1], df[cat_col2])
    if relative_freq:
        tabla = tabla.div(tabla.sum(axis=1), axis=0)
    if tipo == "auto":
        tipo = "heatmap" if df[cat_col2].nunique() > MAX_CATEGORIAS_BARRAS else "barras"

    if tipo == "heatmap":
        fig, ax = plt.subplots(figsize=(max(8, 0.8 * tabla.shape[1] + 3), max(4, 0.6 * tabla.shape[0] + 2)))
        sns.heatmap(tabla, annot=show_values or tabla.size <= 120, cmap="Blues", linewidths=0.5,
                    fmt=".0%" if relative_freq else "d", ax=ax,
                    cbar_kws={"label": "Porcentaje dentro de la fila" if relative_freq else "Conteo",
                              **({"format": PercentFormatter(1.0, decimals=0)} if relative_freq else {})})
        ax.set_title(f"Relación entre {cat_col1} y {cat_col2}")
        ax.tick_params(axis="x", rotation=_rotacion(tabla.columns))
        fig.tight_layout()
        return _cierra(fig, mostrar)

    largo = tabla.stack().rename("valor").reset_index()
    y_limit = (0, largo["valor"].max() * (1 + y_padding))
    chunks = _split_in_chunks(tabla.index.tolist(), size_group)
    figuras = []
    for idx, chunk in enumerate(chunks):
        fig, ax = plt.subplots(figsize=(10, 5.5))
        sns.barplot(data=largo[largo[cat_col1].isin(chunk)], x=cat_col1, y="valor", hue=cat_col2,
                    order=chunk, palette=PALETA, ax=ax)
        ax.set_ylim(y_limit)
        ax.set_title(f"Relación entre {cat_col1} y {cat_col2}{_sufijo(idx, len(chunks))}")
        ax.set_ylabel(f"Porcentaje dentro de cada {cat_col1}" if relative_freq else "Conteo")
        if relative_freq:
            ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.tick_params(axis="x", rotation=_rotacion(chunk))
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(title=cat_col2, frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
        if show_values:
            _anota_barras(ax, porcentaje=relative_freq, decimales=0)
        fig.tight_layout()
        figuras.append(_cierra(fig, mostrar))
    return None if mostrar else (figuras[0] if len(figuras) == 1 else figuras)


# Alias: los notebooks de los Sprints 07 y 08 la llaman así
plot_categorical_relationship_fin = plot_categorical_relationship


# ---------------------------------------------------------------------------
# Categórica - numérica
# ---------------------------------------------------------------------------

def plot_categorical_numerical_relationship(df, categorical_col, numerical_col, show_values=False,
                                            measure="mean", size_group=5, y_padding=0.15,
                                            intervalo=True, mostrar=True):
    """
    Barras con la media (measure="mean") o la mediana (measure="median") de la numérica por categoría,
    ordenadas de mayor a menor.

    intervalo (bool): si es True, añade el intervalo de confianza del 95 % (bootstrap) para que se vea
    cuánta incertidumbre hay detrás de cada barra. Ojo: con variables muy asimétricas (precios,
    ingresos), la media puede no representar bien al grupo; compara con measure="median" o con
    plot_grouped_boxplots.
    """
    if measure not in ("mean", "median"):
        print(f"measure='{measure}' no es válido. Usa 'mean' o 'median'. Se usará 'mean'.")
        measure = "mean"
    orden = df.groupby(categorical_col, observed=True)[numerical_col].agg(measure).sort_values(ascending=False)
    etiqueta = "Media" if measure == "mean" else "Mediana"
    chunks = _split_in_chunks(orden.index.tolist(), size_group)
    figuras = []
    y_max = None
    for idx, chunk in enumerate(chunks):
        fig, ax = plt.subplots(figsize=(10, 5.5))
        sns.barplot(data=df[df[categorical_col].isin(chunk)], x=categorical_col, y=numerical_col,
                    order=chunk, estimator=measure, errorbar=("ci", 95) if intervalo else None,
                    color=COLOR, ax=ax, seed=0)
        if y_max is None:
            y_max = ax.get_ylim()[1] * (1 + y_padding)
        ax.set_ylim(0, y_max)
        ax.set_title(f"{etiqueta} de {numerical_col} por {categorical_col}{_sufijo(idx, len(chunks))}")
        ax.set_ylabel(f"{etiqueta} de {numerical_col}")
        _formato_eje_miles(ax)
        ax.tick_params(axis="x", rotation=_rotacion(chunk))
        ax.spines[["top", "right"]].set_visible(False)
        if show_values:
            _anota_barras(ax, dentro=intervalo)   # con intervalo, dentro de la barra para no pisarlo
        fig.tight_layout()
        figuras.append(_cierra(fig, mostrar))
    return None if mostrar else (figuras[0] if len(figuras) == 1 else figuras)


def plot_grouped_boxplots(df, cat_col, num_col, group_size=5, size_group=None, y_padding=0.05, mostrar=True):
    """Boxplots de num_col por cada categoría de cat_col, de group_size en group_size, con la misma escala."""
    if size_group is not None:
        group_size = size_group
    vmin, vmax = df[num_col].min(), df[num_col].max()
    margen = (vmax - vmin) * y_padding
    chunks = _split_in_chunks(df[cat_col].dropna().unique().tolist(), group_size)
    figuras = []
    for idx, chunk in enumerate(chunks):
        fig, ax = plt.subplots(figsize=(10, 5.5))
        sns.boxplot(data=df[df[cat_col].isin(chunk)], x=cat_col, y=num_col, order=chunk,
                    color="#A9C4DE", ax=ax)
        ax.set_ylim(vmin - margen, vmax + margen)
        ax.set_title(f"Distribución de {num_col} por {cat_col}{_sufijo(idx, len(chunks))}")
        _formato_eje_miles(ax)
        ax.tick_params(axis="x", rotation=_rotacion(chunk))
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        figuras.append(_cierra(fig, mostrar))
    return None if mostrar else (figuras[0] if len(figuras) == 1 else figuras)


def plot_grouped_histograms(df, cat_col, num_col, group_size=5, bins="auto", stat="density", mostrar=True):
    """
    Distribución de num_col para cada categoría de cat_col, superpuestas.

    Todas las categorías usan los mismos intervalos (calculados sobre toda la columna) y, por defecto,
    se pintan en densidad (stat="density"): así se comparan formas aunque los grupos tengan tamaños
    muy distintos. Usa stat="count" si te interesan los conteos absolutos.
    """
    edges = np.histogram_bin_edges(df[num_col].dropna(), bins=bins)
    chunks = _split_in_chunks(df[cat_col].dropna().unique().tolist(), group_size)
    colores = sns.color_palette(PALETA, n_colors=max(len(c) for c in chunks))
    figuras = []
    for idx, chunk in enumerate(chunks):
        fig, ax = plt.subplots(figsize=(10, 5.5))
        for color, cat in zip(colores, chunk):
            datos = df.loc[df[cat_col] == cat, num_col].dropna()
            sns.histplot(datos, bins=edges, stat=stat, element="step", fill=True, alpha=0.15,
                         color=color, label=f"{cat} (n={len(datos)})", ax=ax)
            if len(datos) > 1 and datos.nunique() > 1:
                sns.kdeplot(datos, color=color, ax=ax, linewidth=2, cut=0)
        ax.set_title(f"Distribución de {num_col} por {cat_col}{_sufijo(idx, len(chunks))}")
        ax.set_xlabel(num_col)
        ax.set_ylabel("Densidad" if stat == "density" else "Frecuencia")
        ax.legend(title=cat_col, frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        figuras.append(_cierra(fig, mostrar))
    return None if mostrar else (figuras[0] if len(figuras) == 1 else figuras)


# ---------------------------------------------------------------------------
# Numérica - numérica
# ---------------------------------------------------------------------------

def grafico_dispersion_con_correlacion(df, columna_x, columna_y, tamano_puntos=50, mostrar_correlacion=False,
                                       hue=None, ax=None, mostrar=True):
    """
    Diagrama de dispersión. Con mostrar_correlacion=True añade Pearson (relación lineal) y Spearman
    (relación monótona) al título. Con hue puedes colorear por una categórica: a veces un único
    coeficiente esconde que hay varios grupos con comportamientos distintos.
    """
    fig, ax = (ax.figure, ax) if ax is not None else plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=df, x=columna_x, y=columna_y, s=tamano_puntos, hue=hue, alpha=0.6,
                    color=None if hue else COLOR, palette=PALETA if hue else None, ax=ax)
    titulo = f"{columna_y} frente a {columna_x}"
    if mostrar_correlacion:
        pearson = df[columna_x].corr(df[columna_y])
        spearman = df[columna_x].corr(df[columna_y], method="spearman")
        titulo += f"\nPearson: {_num(pearson)} · Spearman: {_num(spearman)}"
    ax.set_title(titulo)
    ax.set_xlabel(columna_x)
    ax.set_ylabel(columna_y)
    _formato_eje_miles(ax, "x")
    _formato_eje_miles(ax, "y")
    ax.grid(True, alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _cierra(fig, mostrar)


def bubble_plot(df, col_x, col_y, col_size, scale=1000, color=None, ax=None, mostrar=True):
    """
    Dispersión de col_x frente a col_y con el área de cada punto proporcional a col_size
    (tamaño = valor / scale). Incluye una leyenda con tres tamaños de referencia.
    color: columna categórica opcional para colorear los puntos.
    """
    fig, ax = (ax.figure, ax) if ax is not None else plt.subplots(figsize=(10, 7))
    datos = df.dropna(subset=[col_x, col_y, col_size])
    tamanos = datos[col_size].clip(lower=0) / scale
    if color is None:
        ax.scatter(datos[col_x], datos[col_y], s=tamanos, alpha=0.5, color=COLOR, edgecolor="white", linewidth=0.5)
    else:
        for c, (cat, grupo) in zip(sns.color_palette(PALETA, datos[color].nunique()), datos.groupby(color, observed=True)):
            ax.scatter(grupo[col_x], grupo[col_y], s=grupo[col_size].clip(lower=0) / scale, alpha=0.5,
                       color=c, edgecolor="white", linewidth=0.5, label=str(cat))
        leyenda_color = ax.legend(title=color, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1))
        ax.add_artist(leyenda_color)
    # Leyenda de tamaños: mediana, percentil 90 y máximo
    referencias = [datos[col_size].quantile(q) for q in (0.5, 0.9, 1.0)]
    handles = [ax.scatter([], [], s=v / scale, color="gray", alpha=0.4) for v in referencias]
    ax.legend(handles, [_num(v, 0) for v in referencias], title=f"{col_size}\n(mediana, p90, máximo)",
              frameon=False, loc="upper left", bbox_to_anchor=(1.01, 0.6), labelspacing=2.5, borderpad=1.5)
    ax.set_xlabel(col_x)
    ax.set_ylabel(col_y)
    ax.set_title(f"{col_y} frente a {col_x} (área: {col_size})")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _cierra(fig, mostrar)


def scatter_plots_agrupados(df, col_categoria, col_num1, col_num2, mostrar=True):
    """Dispersión de col_num1 frente a col_num2 coloreada por col_categoria."""
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.scatterplot(x=col_num1, y=col_num2, hue=col_categoria, data=df, palette=PALETA, alpha=0.7, ax=ax)
    ax.set_title(f"{col_num2} frente a {col_num1} por {col_categoria}")
    ax.legend(title=col_categoria, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _cierra(fig, mostrar)
