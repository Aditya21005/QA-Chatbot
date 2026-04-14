# Dockerfile to run QA Bot with conda (uses Miniconda image)
# Build: docker build -t qa-bot .
# Run:  docker run --rm -p 8501:8501 qa-bot

FROM continuumio/miniconda3:latest

# Create working directory
WORKDIR /app

# Copy project files
COPY . /app

# Create and activate conda environment, install dependencies
# Use conda to install heavy packages (faiss, pytorch) from conda-forge/pytorch channels
RUN conda update -n base -c defaults conda -y && \
    conda install -y -c conda-forge -c pytorch python=3.10 streamlit python-docx pypdf2 gtts speechrecognition sentence-transformers faiss-cpu pytorch torchvision && \
    # Install remaining packages via pip
    pip install --no-cache-dir langchain langchain-community langchain-core langchain-text-splitters docx2txt && \
    # Clean up
    conda clean -afy && \
    rm -rf /root/.cache/pip

EXPOSE 8501

# Streamlit requires the app path; run Streamlit on container start
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
