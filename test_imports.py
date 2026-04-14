import importlib, traceback
mods = [
    'langchain_community',
    'langchain_core',
    'langchain_huggingface',
    'langchain_community.chat_models',
    'langchain_core.messages',
    'faiss',
    'sentence_transformers',
    'transformers',
    'torch'
]
for m in mods:
    try:
        importlib.import_module(m)
        print(f"{m} OK")
    except Exception:
        print(f"{m} ERR")
        traceback.print_exc()
