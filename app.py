import os
import shutil
import chromadb
import pickle
import streamlit as st
from pypdf import PdfReader
from fpdf import FPDF
from sklearn.feature_extraction.text import TfidfVectorizer

# =====================================================================
# 1. PLATFORM & INTERFACE INITIALIZATION
# =====================================================================
st.set_page_config(
    page_title="Adi's Global RAG Console", 
    layout="wide", 
    page_icon="🔮"
)

# System path mappings
DB_PATH = os.path.join(os.getcwd(), "chroma_db")
MODEL_PATH = os.path.join(os.getcwd(), "vectorizer.pkl")

# Uniform, conflict-free Database Connector Setup
def get_clean_collection():
    db_client = chromadb.PersistentClient(
        path=DB_PATH,
        settings=chromadb.Settings(anonymized_telemetry=False, allow_reset=True)
    )
    return db_client.get_or_create_collection(
        name="app_collection", 
        metadata={"hnsw:space": "cosine"}
    )

# =====================================================================
# 2. HIGH-OCTANE CYBERPUNK INTERACTIVE CSS INTERFACE
# =====================================================================
st.markdown("""
    <style>
        /* Global backdrop tweaks for ultra-deep darkness */
        .stApp {
            background-color: #060919 !important;
        }
        
        /* Sci-fi Gradient Text for primary titles */
        h1, h2, h3, .stMarkdown div p strong {
            background: linear-gradient(90deg, #FF3366 0%, #3366FF 100%) !important;
            -webkit-background-clip: text !important;
            -webkit-text-fill-color: transparent !important;
            font-family: 'Courier New', monospace !important;
            font-weight: 900 !important;
            letter-spacing: 1px;
        }
        
        /* Interactive Neon Pulsing Cards */
        div[data-testid="stFileUploader"], div[data-testid="stExpander"], div.stAlert {
            border: 1px solid rgba(51, 102, 255, 0.3) !important;
            border-radius: 12px !important;
            background: linear-gradient(145deg, #0f1326, #131936) !important;
            box-shadow: 0 0 15px rgba(6, 9, 25, 0.6) !important;
            transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
        }
        
        /* Glow reaction when mouse hovers over panels */
        div[data-testid="stFileUploader"]:hover, div[data-testid="stExpander"]:hover {
            border: 1px solid #FF3366 !important;
            box-shadow: 0 0 25px rgba(255, 51, 102, 0.25) !important;
            transform: translateY(-2px);
        }
        
        /* Dynamic Numeric Readouts */
        div[data-testid="stMetricValue"] {
            font-size: 2.2rem !important;
            font-weight: 800 !important;
            color: #00FFCC !important;
            text-shadow: 0 0 15px rgba(0, 255, 204, 0.4) !important;
            font-family: 'Courier New', monospace !important;
        }
        
        div[data-testid="stMetricLabel"] {
            color: #8A99AD !important;
            font-size: 0.8rem !important;
            text-transform: uppercase !important;
            letter-spacing: 2px !important;
        }
        
        /* Interactive Sci-Fi Input Fields */
        .stTextInput input {
            background-color: #090d22 !important;
            color: #00FFCC !important;
            border: 1px solid rgba(51, 102, 255, 0.4) !important;
            border-radius: 8px !important;
            height: 48px !important;
            font-family: monospace !important;
            box-shadow: inset 0 0 10px rgba(0,0,0,0.5) !important;
            transition: all 0.3s ease;
        }
        .stTextInput input:focus {
            border-color: #FF3366 !important;
            box-shadow: 0 0 15px rgba(255, 51, 102, 0.3) !important;
            color: #FFFFFF !important;
        }
        
        /* Custom Terminal Styled Buttons */
        .stButton button {
            background: linear-gradient(90deg, #3366FF, #FF3366) !important;
            color: white !important;
            border: none !important;
            border-radius: 6px !important;
            padding: 10px 24px !important;
            font-weight: bold !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 15px rgba(255, 51, 102, 0.2) !important;
        }
        .stButton button:hover {
            transform: scale(1.03) !important;
            box-shadow: 0 0 25px rgba(255, 51, 102, 0.5) !important;
            color: #00FFCC !important;
        }
    </style>
""", unsafe_allow_html=True)

# =====================================================================
# 3. INTERACTIVE HUD STATUS BANNER
# =====================================================================
st.markdown("### 📡 SYSTEM INFRASTRUCTURE MONITOR")

st.markdown("""
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px;">
        <div style="background: rgba(51, 102, 255, 0.05); border-left: 4px solid #3366FF; padding: 15px; border-radius: 4px;">
            <div style="font-size: 0.75rem; color: #8A99AD; letter-spacing: 1px;">CONSOLE ENGINE OPERATIONAL MODE</div>
            <div style="font-size: 1.2rem; color: #FFFFFF; font-weight: bold; font-family: monospace; margin-top: 5px;">⚡ DECK_SANDBOX_V1</div>
        </div>
        <div style="background: rgba(0, 255, 204, 0.05); border-left: 4px solid #00FFCC; padding: 15px; border-radius: 4px;">
            <div style="font-size: 0.75rem; color: #8A99AD; letter-spacing: 1px;">ENCRYPTION & PRIVACY LOGIC</div>
            <div style="font-size: 1.2rem; color: #00FFCC; font-weight: bold; font-family: monospace; margin-top: 5px;">🔒 LOCAL_COLD_ISOLATION</div>
        </div>
        <div style="background: rgba(255, 51, 102, 0.05); border-left: 4px solid #FF3366; padding: 15px; border-radius: 4px;">
            <div style="font-size: 0.75rem; color: #8A99AD; letter-spacing: 1px;">MATRIX VECTOR DATABANK</div>
            <div style="font-size: 1.2rem; color: #FF3366; font-weight: bold; font-family: monospace; margin-top: 5px;">🔥 CHROMADB_ACTIVE</div>
        </div>
    </div>
""", unsafe_allow_html=True)

st.divider()

# =====================================================================
# 4. PRIMARY USER WORKSPACE LAYOUT
# =====================================================================
st.markdown("<h2>🔮 COGNITIVE RAG DATA MATRIX DECK</h2>", unsafe_allow_html=True)
st.caption("Inject documentation matrix clusters, compute multi-dimensional floating tensor fields, and run offline vector similarities.")

workspace_left, workspace_right = st.columns([1, 2], gap="large")

# --- LEFT SIDEBAR: PIPELINE MANAGEMENT UNITS ---
with workspace_left:
    st.markdown("### 🛠️ PIPELINE CONTROL PANEL")
    
    # BOX 1: RAW SOURCE FILE CONVERTER ENGINE
    st.markdown("#### 🛰️ 01. SOURCE FILE INTERCEPTOR")
    raw_file = st.file_uploader(
        "Feed raw system scripts (.txt, .py, .c, .cpp) into the grid:", 
        type=["txt", "py", "c", "java", "cpp"],
        key="converter_input"
    )
    
    if raw_file is not None:
        raw_content = raw_file.read().decode("utf-8")
        
        st.markdown("<div style='color:#00FFCC; font-family:monospace; font-size:0.85rem; margin-bottom:5px;'>⚡ Re-compiling system streams to structured PDF matrices...</div>", unsafe_allow_html=True)
        
        pdf_gen = FPDF()
        pdf_gen.add_page()
        pdf_gen.set_font("Arial", size=11)
        
        for code_line in raw_content.split("\n"):
            clean_line = code_line.encode('latin-1', 'replace').decode('latin-1')
            pdf_gen.cell(200, 6, txt=clean_line, ln=1)
            
        output_name = f"converted_{os.path.splitext(raw_file.name)[0]}.pdf"
        pdf_gen.output(output_name)
        
        st.markdown(f"<div style='border:1px solid #00FFCC; padding:10px; background:rgba(0,255,204,0.1); color:#00FFCC; font-family:monospace; border-radius:6px; font-size:0.85rem;'>📂 COMPILE COMPLETE // ASSET: {output_name}</div><br>", unsafe_allow_html=True)
        
        with open(output_name, "rb") as f_dl:
            st.download_button(
                label="📥 DOWNLOAD DIGITAL ASSET PACK",
                data=f_dl,
                file_name=output_name,
                mime="application/pdf"
            )
            
    st.divider()
    
    # BOX 2: VECTOR STORAGE TARGET FILE UPLOADER
    # BOX 2: VECTOR STORAGE TARGET FILE UPLOADER
    st.markdown("#### ⚡ 02. VECTOR INJECTION CORE")
    target_pdf = st.file_uploader(
        "Load core PDF payload into local vector memory array:", 
        type=["pdf"],
        key="vector_uploader"
    )
    
    # ADD THIS NEW CAPACITY TAG HERE:
    st.markdown("<div style='color:#FF3366; font-family:monospace; font-size:0.75rem; margin-bottom:10px; font-weight:bold;'>⚠️ CRITICAL PARAMETER: System optimized for assets up to 100 pages (~5,000 text lines).</div>", unsafe_allow_html=True)
    
    if target_pdf is not None:
        try:
            db_client_reset = chromadb.PersistentClient(
                path=DB_PATH,
                settings=chromadb.Settings(anonymized_telemetry=False, allow_reset=True)
            )
            db_client_reset.reset()
        except:
            pass
            
        if os.path.exists(MODEL_PATH):
            try: os.remove(MODEL_PATH)
            except: pass
            
        pdf_reader = PdfReader(target_pdf)
        extracted_chunks = []
        
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                lines = page_text.split("\n")
                for line in lines:
                    clean_line = line.strip()
                    if len(clean_line) > 10:
                        extracted_chunks.append(clean_line)
                        
        if len(extracted_chunks) == 0:
            st.error("INJECTION TERMINATED // ZERO TEXT CHUNKS REGISTERED")
        else:
            tfidf_engine = TfidfVectorizer(stop_words='english')
            tfidf_matrix = tfidf_engine.fit_transform(extracted_chunks)
            dense_vectors = tfidf_matrix.toarray().tolist()
            vocabulary_keys = tfidf_engine.get_feature_names_out()
            
            with open(MODEL_PATH, "wb") as f_model:
                pickle.dump((tfidf_engine, vocabulary_keys), f_model)
                
            collection = get_clean_collection()
            string_ids = [f"chunk_id_{i}" for i in range(len(extracted_chunks))]
            
            # Safe Batch Processing Loop (Bypasses SQLite 5461 limit completely)
            batch_size = 1000
            for i in range(0, len(extracted_chunks), batch_size):
                end_chunk = min(i + batch_size, len(extracted_chunks))
                collection.add(
                    embeddings=dense_vectors[i:end_chunk],
                    documents=extracted_chunks[i:end_chunk],
                    ids=string_ids[i:end_chunk]
                )
                
            st.markdown("<div style='border:1px solid #FF3366; padding:12px; background:rgba(255,51,102,0.1); color:#FF3366; font-family:monospace; font-weight:bold; text-align:center; box-shadow: 0 0 15px rgba(255,51,102,0.2); border-radius:8px;'>🔒 TARGET VECTOR CHUNKS EXTRACTED // MEMORY LOCK CODES CACHED</div>", unsafe_allow_html=True)

# --- RIGHT SIDEBAR: INTELLIGENT RETRIEVAL & MATRIX CODES ---
with workspace_right:
    st.markdown("### 📊 TELEMETRY ANALYTICS PANEL")
    
    if os.path.exists(MODEL_PATH) and os.path.exists(DB_PATH):
        try:
            with open(MODEL_PATH, "rb") as f_model:
                _, vocab_keys = pickle.load(f_model)
            collection = get_clean_collection()
            total_blocks = collection.count()
            
            stat_col1, stat_col2 = st.columns(2)
            with stat_col1:
                st.metric(label="VECTOR ALGEBRA DIMENSIONS", value=f"{len(vocab_keys)} D")
            with stat_col2:
                st.metric(label="INDEXED DATA NODES", value=str(total_blocks))
        except:
            st.markdown("<div style='color:#FF3366; font-family:monospace;'>[!] Initializing hardware data channels...</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div style='border:1px dashed rgba(51,102,255,0.3); padding:20px; color:#8A99AD; font-family:monospace; text-align:center; border-radius:8px;'>💾 DECK IDLE // Waiting for vector core uploader payload injection...</div>", unsafe_allow_html=True)
        
    st.divider()
    
    # SECT 2: SEARCH PROMPT ZONE
    st.markdown("### 🔍 COGNITIVE TELEMETRY INTERROGATOR")
    user_query = st.text_input("Interrogate database node clusters:", placeholder="Input target keywords or terms here...")
    
    if user_query:
        if not (os.path.exists(MODEL_PATH) and os.path.exists(DB_PATH)):
            st.markdown("<div style='color:#FF3366; font-family:monospace;'>[!] ERROR: QUERY ROUTE FAULT // MEMORY BANKS ARE VACANT</div>", unsafe_allow_html=True)
        else:
            with open(MODEL_PATH, "rb") as f_model:
                tfidf_engine, vocab_keys = pickle.load(f_model)
                
            query_vector = tfidf_engine.transform([user_query]).toarray().tolist()[0]
            
            collection = get_clean_collection()
            retrieval_payload = collection.query(
                query_embeddings=[query_vector],
                n_results=1
            )
            
            st.markdown("#### 🔬 TARGET DATA STREAM CORRELATION DETECTED:")
            if retrieval_payload and retrieval_payload['documents'] and len(retrieval_payload['documents'][0]) > 0:
                matched_document_text = retrieval_payload['documents'][0][0]
                
                st.markdown(f"""
                    <div style="border:1px solid #00FFCC; background:rgba(0,255,204,0.03); padding:18px; border-radius:8px; box-shadow:0 0 15px rgba(0,255,204,0.1); color:#FFFFFF; font-family: 'Segoe UI', sans-serif; line-height:1.6;">
                        <span style="color:#00FFCC; font-family:monospace; font-weight:bold; font-size:0.8rem; display:block; margin-bottom:8px;">[✓] HIGH PROBABILITY SIMILARITY MATCH FOUND:</span>
                        {matched_document_text}
                    </div>
                """, unsafe_allow_html=True)
                
                st.divider()
                with st.expander("📐 INTERACTIVE VECTOR TENSOR SPATIAL VALUES", expanded=True):
                    coordinate_json_map = {}
                    for token_idx, float_weight in enumerate(query_vector):
                        if float_weight > 0:
                            matched_keyword = vocab_keys[token_idx]
                            coordinate_json_map[matched_keyword] = round(float_weight, 4)
                            
                    if coordinate_json_map:
                        st.json(coordinate_json_map)
                    else:
                        st.markdown("<div style='color:#8A99AD; font-family:monospace;'>Vector density zero across target document indices.</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div style='color:#FF3366; font-family:monospace;'>[!] SIMILARITY SCAN NEGATIVE // NO NODES CORRELATED</div>", unsafe_allow_html=True)

# =====================================================================
# 5. PLATFORM COPYRIGHT FOOTER UNIT
# =====================================================================
st.markdown("<br><br><hr><center style='color:#566375; font-family:monospace; font-size:0.75rem;'>ADI_SYSTEM_CORE_CONSOLE_DECK • RUNNING SECURE LOCAL SANDBOX ENVIRONMENT V1.0</center>", unsafe_allow_html=True)