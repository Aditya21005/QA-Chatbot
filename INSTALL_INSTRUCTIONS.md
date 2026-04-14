Quick local run (Windows PowerShell)

1. Open PowerShell as your user (not admin needed), then:

Set-Location -LiteralPath 'E:\CHATBOT\CHATBOT'

2. Create & activate a virtual environment and install Streamlit:

python -m venv .venv
# If activation is blocked by policy, allow for this session:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force
. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install streamlit

3. Run the app:

streamlit run app.py

Full feature (Conda recommended for Windows):

conda create -n chatbot python=3.10 -y
conda activate chatbot
conda install -c conda-forge -c pytorch streamlit python-docx pyaudio pypdf2 gtts speechrecognition sentence-transformers faiss-cpu pytorch torchvision -y
pip install langchain langchain-community langchain-core langchain-text-splitters docx2txt
streamlit run app.py

Docker (Linux/Windows with Docker Desktop):

# Build image
docker build -t qa-bot .
# Run (maps host 8501 to container 8501)
docker run --rm -p 8501:8501 qa-bot

Notes:
- FAISS and PyAudio are easier to install via conda on Windows.
- The app includes a fallback mode so Streamlit will run even without the full ML stack; full RAG/LLM features require the optional packages and LLM/provider configuration.
