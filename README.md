# QA Bot (CHATBOT)

QA Bot is a local-first, document-grounded conversational assistant for asking questions over your uploaded documents (PDF, DOCX, TXT). It combines fast retrieval (FAISS) with a local LLM (Ollama + llama3) using a Retrieval-Augmented Generation (RAG) pipeline, and includes optional voice I/O so you can speak queries and hear answers.

## Why this project is valuable (USP)

- **Local-first RAG**: combine FAISS retrieval with a local LLM (Ollama + llama3) for fast, private, and accurate answers grounded in your documents.
- **Multi-format ingestion**: PDF, DOCX, and plain text are supported with robust extraction and chunking for high-recall retrieval.
- **Voice-enabled UX**: Speech-to-text and text-to-speech integration for hands-free question answering.
- **Graceful fallback mode**: if optional ML packages (LangChain / FAISS / embeddings) are missing, the app still works with lightweight substring search and basic TTS.
- **Streamlit UI**: one-click upload, process, chat and clear — no frontend work needed.
- **Easy experimentation**: change model name & base URL in the sidebar to try different LLM endpoints or Ollama models.

## What makes this project different (Extra differentiators)

- **Offline privacy posture** — keeps sensitive documents local by running the model via Ollama on your machine.
- **Modular pipeline** — clearly separated functions (extract -> chunk -> embed -> index -> retrieve -> answer), easy to swap components (embeddings, vectorstore, LLM).
- **Configurable embeddings** — uses HuggingFace sentence-transformer models (configurable) with explicit defaults tuned for speed/accuracy tradeoffs.
- **Lightweight developer UX** — scripts and Dockerfile included for quick local deployment and reproducibility.
- **Console/UX polish** — noisy HF/transformers logs are suppressed, dark-mode friendly UI tweaks, and clear fallback messaging in the interface.

## Quick features

- Document-based Q&A (PDF, DOCX, TXT)
- RAG with FAISS vector store
- Local LLM support via Ollama + llama3
- Voice input/output (SpeechRecognition + gTTS, optional)
- Streamlit-based interactive UI
- Fallback retrieval when heavy dependencies are not present

## Requirements

To run this project, you will need:

- Python 3.8+ (3.12 tested)
- Streamlit
- Ollama (with downloaded model e.g. `llama3`) running locally
- Optional (for full RAG): langchain (or langchain-community/core packages), langchain-huggingface, faiss-cpu, sentence-transformers
- Optional (voice): SpeechRecognition, gTTS

## Quick start (Windows)

Follow these steps to get your project running locally:

1. Clone the repo and enter the project folder:
    ```bash
    git clone <repo-url>
    cd CHATBOT
    ```

2. Create and activate a virtual environment:
    ```bash
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    ```

3. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
    (If you need `langchain-huggingface` or `faiss-cpu` and they are not in requirements, install them:)
    ```bash
    pip install langchain-huggingface faiss-cpu sentence-transformers
    ```

4. Install and run Ollama & pull a model (one-time):
    - Install Ollama (https://ollama.com/docs)
    - Pull a model, e.g. `ollama pull llama3`
    - Start the Ollama server if required (some setups use `ollama serve`)

5. Run the app with the virtualenv Python:
    ```bash
    .venv\Scripts\python.exe -m streamlit run app.py
    ```

## Notes and tips

- If the sidebar shows "Running in fallback mode": optional ML libraries failed to import. Either install the missing packages into the active environment, or continue using fallback retrieval.
- You may see informational Hugging Face / Transformers warnings when loading embedding models; they are harmless. The app suppresses most noisy logs but you can also set `HF_TOKEN` to avoid rate limits when downloading models.
- If embeddings fail, try installing `langchain-huggingface` and explicitly specifying an embedding `model_name` in the app settings.

## Configuration

- Ollama model and base URL can be changed from the sidebar (`llama3` and `http://localhost:11434` by default).
- Embedding model is configurable in the `build_vectorstore` function (defaults to a compact sentence-transformer for speed).

## Troubleshooting

- "Advanced ML features unavailable" — ensure you activated the same virtual environment where you installed the heavy packages and restart Streamlit.
- "Ollama not reachable" — ensure Ollama is installed, the model is pulled, and the base URL is correct. Try `curl http://localhost:11434` to check connectivity.
- HF model download rate limits — set `HF_TOKEN` environment variable when downloading from the Hugging Face hub.

## Contributing

Contributions, bug reports and improvements are welcome. Open an issue or PR with a concise description and steps to reproduce.

## License & Credits

- MIT License (or choose your preferred license)
- Built with Streamlit, LangChain, FAISS, Ollama (llama3), Hugging Face sentence-transformers, SpeechRecognition and gTTS.

If you want, I can also:
- Produce a concise one-paragraph project blurb for your GitHub homepage
- Create a short README badge set and quick 'Getting started' code block
- Generate a README that focuses on deployment (Docker + cloud) instead of local-first usage
