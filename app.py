import os
import tempfile
import base64
import warnings
import logging

# Suppress annoying HuggingFace and Transformers warnings
os.environ["TOKENIZERS_PARALLELISM"] = "false"
warnings.filterwarnings("ignore")
logging.getLogger("transformers").setLevel(logging.ERROR)

try:
    import streamlit as st
except Exception as e:
    raise RuntimeError("Streamlit is required to run this app. Install it with `pip install streamlit`.")

# Try to import optional heavy dependencies
HAS_LANGCHAIN = False
HAS_FAISS = False
HAS_GTTs = False
HAS_SPEECH = False
HAS_PYPDF2 = False
HAS_DOCX = False

try:
    from langchain_community.chat_models import ChatOllama
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.messages import AIMessage, HumanMessage
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_text_splitters import CharacterTextSplitter
    from langchain_community.vectorstores import FAISS
    from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
    HAS_LANGCHAIN = True
    HAS_FAISS = True
except Exception:
    # heavy ML stack not available; we'll run a fallback mode
    AIMessage = None
    HumanMessage = None

try:
    from gtts import gTTS
    from gtts.tts import gTTSError
    HAS_GTTs = True
except Exception:
    HAS_GTTs = False

try:
    import speech_recognition as sr
    HAS_SPEECH = True
except Exception:
    HAS_SPEECH = False

try:
    import PyPDF2
    HAS_PYPDF2 = True
except Exception:
    HAS_PYPDF2 = False

try:
    import docx
    HAS_DOCX = True
except Exception:
    HAS_DOCX = False

# Utilities for fallback
def extract_text_from_file(uploaded_file):
    name = uploaded_file.name
    ext = os.path.splitext(name)[1].lower()
    data = uploaded_file.read()

    # Try simple text decode
    if ext == ".txt":
        try:
            return data.decode('utf-8', errors='ignore')
        except Exception:
            return ''

    if ext == ".pdf" and HAS_PYPDF2:
        try:
            reader = PyPDF2.PdfReader(open(uploaded_file.name, 'rb'))
        except Exception:
            # fallback: use in-memory bytes
            try:
                from io import BytesIO
                reader = PyPDF2.PdfReader(BytesIO(data))
            except Exception:
                return ''
        text = []
        try:
            for page in reader.pages:
                text.append(page.extract_text() or '')
            return '\n'.join(text)
        except Exception:
            return ''

    if (ext == '.docx' or ext == '.doc') and HAS_DOCX:
        try:
            from docx import Document
            from io import BytesIO
            doc = Document(BytesIO(data))
            paragraphs = [p.text for p in doc.paragraphs]
            return '\n'.join(paragraphs)
        except Exception:
            return ''

    # Generic binary fallback: try to decode
    try:
        return data.decode('utf-8', errors='ignore')
    except Exception:
        return ''

def build_vectorstore(documents):
    if not HAS_LANGCHAIN: return None
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    lc_docs = []
    for d in documents:
        if d['text'].strip():
            lc_docs.append(Document(page_content=d['text'], metadata={'source': d['name']}))

    if not lc_docs:
        return None

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(lc_docs)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    db = FAISS.from_documents(chunks, embeddings)
    return db

def ask_rag(query, db, ollama_model="llama3", ollama_base_url="http://localhost:11434"):
    if not HAS_LANGCHAIN: return "Langchain not available."
    try:
        llm = ChatOllama(model=ollama_model, base_url=ollama_base_url)
        retriever = db.as_retriever(search_kwargs={"k": 5})
        docs = retriever.invoke(query)
        context = "\n\n".join([f"--- Source: {d.metadata.get('source', 'Unknown')} ---\n{d.page_content}" for d in docs])

        prompt = f"You are a helpful AI assistant. Use the following extracted context from uploaded documents to answer the user's question accurately. If the context does not contain the answer, say 'I cannot find the answer in the provided documents.'\n\nContext:\n{context}\n\nQuestion:\n{query}\n\nAnswer:"

        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return f"❌ **Error generating response:** {str(e)}\n\n*Make sure Ollama is installed and running locally (`ollama serve`), and you have pulled the model (`ollama pull {ollama_model}`).*"

# Fallback text-to-speech
def text_to_speech_fallback(text):
    if not HAS_GTTs:
        return None
    try:
        tts = gTTS(text=text, lang='en')
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            tts.save(fp.name)
            return fp.name
    except Exception:
        return None

# Fallback simple retrieval: substring search in uploaded texts
def simple_retrieve_answer(query, documents):
    query_l = query.lower()
    matches = []
    for doc in documents:
        txt = doc.get('text', '').lower()
        if not txt:
            continue
        if query_l in txt:
            # find a short snippet
            idx = txt.find(query_l)
            start = max(0, idx - 200)
            end = min(len(txt), idx + len(query_l) + 200)
            snippet = doc.get('text', '')[start:end]
            matches.append({'name': doc.get('name'), 'snippet': snippet})
    if not matches:
        return "Fallback: I couldn't find exact matches in the uploaded documents. Try a different query."
    # Build a simple answer summarizing matches
    answer_parts = []
    for m in matches[:3]:
        answer_parts.append(f"From **{m['name']}**: ...{m['snippet']}...")
    return "Fallback retrieval found the following snippets (LLM unavailable):\n\n" + "\n\n".join(answer_parts)

# Streamlit UI
st.set_page_config(page_title='CHATBOT', page_icon='🤖', layout='wide')

with st.sidebar:
    st.title('🤖 CHATBOT')
    if HAS_LANGCHAIN and HAS_FAISS:
        st.success('✅ Advanced RAG Database available')
        st.header('LLM Settings')
        ollama_model = st.text_input('Ollama Model Name', value='llama3')
        ollama_base_url = st.text_input('Ollama Base URL', value='http://localhost:11434')
        st.session_state.ollama_model = ollama_model
        st.session_state.ollama_base_url = ollama_base_url
    else:
        st.info('⚠️ Running in fallback mode. Advanced ML features are unavailable.')
    
    st.header('Document Upload')
    uploaded_files = st.file_uploader('Upload documents (TXT/PDF/DOCX supported)', accept_multiple_files=True)
    if 'documents' not in st.session_state:
        st.session_state.documents = []

    if st.button('Process Documents', use_container_width=True, type='primary'):
        if not uploaded_files:
            st.warning('Please upload one or more files first.')
        else:
            docs = []
            with st.spinner('Reading files...'):
                for f in uploaded_files:
                    try:
                        text = extract_text_from_file(f)
                        docs.append({'name': f.name, 'text': text})
                    except Exception as e:
                        st.error(f'Error processing {f.name}: {e}')
            st.session_state.documents = docs
            
            if HAS_LANGCHAIN and HAS_FAISS:
                with st.spinner('Building Vector Database (Chunking & Embedding)...'):
                    db = build_vectorstore(docs)
                    st.session_state.vectorstore = db
                    if db:
                        st.success(f'Successfully built Vector Database from {len(docs)} documents.')
                    else:
                        st.warning('Could not extract meaningful text for RAG.')
            else:
                st.success(f'Processed {len(docs)} documents (fallback).')

    if st.button('Clear Documents', use_container_width=True):
        st.session_state.documents = []
        if 'vectorstore' in st.session_state:
            st.session_state.vectorstore = None
        st.success('Cleared uploaded documents.')

    st.markdown('---')
    st.caption('To enable full features, install the optional packages listed in README (LangChain, FAISS) and ensure a Python environment with those packages is used. Also requires local Ollama instance for the LLM.')

# Main chat area
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

st.header('💬 Chat with your Documents')

for msg in st.session_state.chat_history:
    who = msg.get('role', 'ai')
    with st.chat_message('AI' if who == 'ai' else 'human'):
        st.markdown(msg.get('content', ''))

if user_input := st.chat_input('Type your message here...'):
    # append human message
    st.session_state.chat_history.append({'role': 'human', 'content': user_input})
    
    with st.chat_message('human'):
        st.markdown(user_input)

    # generate response
    with st.spinner("Thinking..."):
        if st.session_state.get('vectorstore'):
            resp = ask_rag(
                query=user_input, 
                db=st.session_state.vectorstore, 
                ollama_model=st.session_state.get('ollama_model', 'llama3'),
                ollama_base_url=st.session_state.get('ollama_base_url', 'http://localhost:11434')
            )
        elif st.session_state.get('documents'):
            resp = simple_retrieve_answer(user_input, st.session_state.get('documents'))
        else:
            resp = 'Please upload and process one or more documents first.'

    st.session_state.chat_history.append({'role': 'ai', 'content': resp})

    # display AI message
    with st.chat_message('AI'):
        st.markdown(resp)

    # text to speech if available
    audio_file = text_to_speech_fallback(resp)
    if audio_file:
        st.audio(audio_file, format='audio/mp3')
        try:
            os.remove(audio_file)
        except Exception:
            pass

# Show uploaded documents summary
if st.session_state.get('documents'):
    st.markdown("---")
    st.subheader('📑 Processed Documents')
    for d in st.session_state.documents:
        st.caption(f"📄 **{d.get('name')}** - {len(d.get('text',''))} chars")

# Small CSS improvements
st.markdown('''
<style>
/* Remove the hardcoded sidebar background that breaks dark mode */
[data-testid="stSidebar"] {
    padding-top: 1rem;
}
</style>
''', unsafe_allow_html=True)