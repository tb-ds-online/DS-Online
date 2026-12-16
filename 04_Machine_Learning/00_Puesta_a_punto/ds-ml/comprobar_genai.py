"""Comprobación de la parte de IA generativa (antes del Sprint 13).

Antes de ejecutarlo:
    uv sync --group genai
    ollama pull llama3.2:3b
    ollama pull nomic-embed-text
Después:
    uv run python comprobar_genai.py
"""
import os, sys

os.environ.setdefault("TQDM_DISABLE", "1")
MODELO_CHAT = "llama3.2:3b"
MODELO_EMBED = "nomic-embed-text"
ok = True

def linea(nombre, fn):
    global ok
    try:
        detalle = fn()
        print(f"OK     {nombre}" + (f"  ({detalle})" if detalle else ""))
    except Exception as e:
        ok = False
        print(f"FALLA  {nombre}: {type(e).__name__}: {e}")

def librerias():
    import importlib.metadata as md
    import langchain, langchain_ollama, ollama  # noqa: F401
    return ", ".join(f"{p} {md.version(p)}" for p in ["langchain", "langchain-ollama", "ollama"])
linea("Librerías de LangChain y Ollama", librerias)

def servidor():
    import ollama
    modelos = {m.model for m in ollama.list().models}
    faltan = [m for m in (MODELO_CHAT, MODELO_EMBED) if not any(x.startswith(m) for x in modelos)]
    if faltan:
        raise RuntimeError(f"falta descargar: {', '.join(faltan)} (ollama pull <modelo>)")
    return f"{len(modelos)} modelos descargados"
linea("Ollama en marcha y modelos descargados", servidor)

def chat():
    from langchain_ollama import ChatOllama
    r = ChatOllama(model=MODELO_CHAT, temperature=0).invoke("Responde solo con la palabra: listo")
    return r.content.strip()[:40]
linea(f"Respuesta de {MODELO_CHAT}", chat)

def embeddings():
    from langchain_ollama import OllamaEmbeddings
    v = OllamaEmbeddings(model=MODELO_EMBED).embed_query("pedido devuelto")
    return f"vector de {len(v)} dimensiones"
linea(f"Embeddings con {MODELO_EMBED}", embeddings)

print("\nTodo listo." if ok else "\nRevisa las líneas con FALLA. Si Ollama no responde, ábrelo (Windows y macOS) o ejecuta `ollama serve` (Linux).")
sys.exit(0 if ok else 1)
