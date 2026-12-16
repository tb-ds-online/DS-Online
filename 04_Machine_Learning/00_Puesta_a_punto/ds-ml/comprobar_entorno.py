"""Comprobación del entorno del bloque de ML. Ejecutar con: uv run python comprobar_entorno.py"""
import os, sys, tempfile, pathlib, importlib.metadata as md

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("TQDM_DISABLE", "1")
ok = True
def linea(nombre, fn):
    global ok
    try:
        detalle = fn()
        print(f"OK     {nombre}" + (f"  ({detalle})" if detalle else ""))
    except Exception as e:
        ok = False
        print(f"FALLA  {nombre}: {type(e).__name__}: {e}")

def version_python():
    assert sys.version_info >= (3, 14), f"tienes {sys.version.split()[0]}"
    return sys.version.split()[0]
linea("Python 3.14 o superior", version_python)

def pandas_polars_duckdb():
    import pandas as pd, polars as pl, duckdb
    df = pd.DataFrame({"x": [1, 2, 3]})
    assert pl.from_pandas(df)["x"].sum() == 6
    assert duckdb.sql("select sum(x) from df").fetchall()[0][0] == 6
    return f"pandas {pd.__version__}, polars {pl.__version__}, duckdb {duckdb.__version__}"
linea("pandas, Polars y DuckDB", pandas_polars_duckdb)

def sklearn_mlflow():
    import mlflow
    from sklearn.datasets import load_iris
    from sklearn.linear_model import LogisticRegression
    X, y = load_iris(return_X_y=True)
    tmp = tempfile.mkdtemp()
    mlflow.set_tracking_uri(f"sqlite:///{pathlib.Path(tmp) / 'mlflow.db'}")
    with mlflow.start_run():
        acc = LogisticRegression(max_iter=500).fit(X, y).score(X, y)
        mlflow.log_metric("accuracy", acc)
    return f"mlflow {mlflow.__version__}"
linea("scikit-learn + MLflow", sklearn_mlflow)

def boosting():
    import xgboost, lightgbm, hyperopt, imblearn
    return f"xgboost {xgboost.__version__}, lightgbm {lightgbm.__version__}"
linea("XGBoost, LightGBM, Hyperopt, imbalanced-learn", boosting)

def gx_check():
    import great_expectations as gx, pandas as pd
    ctx = gx.get_context(mode="ephemeral")
    batch = ctx.data_sources.add_pandas("p").add_dataframe_asset("a").add_batch_definition_whole_dataframe("b").get_batch(
        batch_parameters={"dataframe": pd.DataFrame({"precio": [10, 20, 30]})})
    r = batch.validate(gx.expectations.ExpectColumnValuesToBeBetween(column="precio", min_value=0))
    assert r.success
    return f"great_expectations {gx.__version__}"
linea("Great Expectations", gx_check)

def dbt_check():
    from dbt.version import __version__
    md.version("dbt-duckdb")
    return f"dbt-core {__version__}, dbt-duckdb {md.version('dbt-duckdb')}"
linea("dbt con DuckDB", dbt_check)

print("\nTodo listo." if ok else "\nRevisa las líneas con FALLA antes del 25 de enero.")
