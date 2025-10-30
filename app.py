# app.py (FINAL & DEFINITIVE Version)
import streamlit as st
import chromadb
import ollama
import os
import subprocess
from langchain_ollama import OllamaEmbeddings
from config import ADMIN_PASSWORD

# --- Configuration ---
LLM_MODEL = "llama3"
DB_PATH = "chroma_db"
COLLECTION_NAME = "company_knowledge"
DOCUMENTS_DIR = "documents"

# --- Helper Functions ---
@st.cache_resource
def get_retriever():
    """Initializes the vector store retriever."""
    try:
        client = chromadb.PersistentClient(path=DB_PATH)
        collections = client.list_collections()
        if not any(c.name == COLLECTION_NAME for c in collections) or client.get_collection(name=COLLECTION_NAME).count() == 0:
            st.warning("Knowledge base is empty. Please use the Admin page to process documents.", icon="⚠️")
            return None
            
        embeddings = OllamaEmbeddings(model=LLM_MODEL)
        from langchain_community.vectorstores import Chroma
        vector_store = Chroma(client=client, collection_name=COLLECTION_NAME, embedding_function=embeddings)
        return vector_store.as_retriever(search_kwargs={"k": 12})
        
    except Exception as e:
        st.error(f"Failed to initialize knowledge base: {e}")
        return None

def generate_search_query(question):
    """Refines the user's question into a better search query."""
    prompt = f"Based on the user's question: '{question}', generate a concise search query focusing on keywords and key concepts. Output ONLY the refined search query."
    try:
        response = ollama.generate(model=LLM_MODEL, prompt=prompt, stream=False)
        return response['response'].strip()
    except Exception:
        return question

# --- Application Pages ---
def run_chatbot_page():
    st.title("Strikin Company Knowledge Chatbot")
    retriever = get_retriever()

    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": "How can I help you today?"}]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sources" in msg and msg["sources"]:
                with st.expander("View Sources"):
                    for source in msg["sources"]: st.info(source)

    if prompt := st.chat_input("Ask a question about company documents..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.markdown(prompt)

        with st.chat_message("assistant"):
            if not retriever:
                st.error("Knowledge base is not initialized. Please go to the Admin page.")
                st.stop()

            response_placeholder, full_response, source_info = st.empty(), "", []
            try:
                with st.spinner("Analyzing question and searching documents..."):
                    refined_query = generate_search_query(prompt)
                    retrieved_docs = retriever.invoke(refined_query)
                
                context_text = "\n\n---\n\n".join([doc.page_content for doc in retrieved_docs])
                final_prompt = f"""
                You are a professional Q&A assistant for the company "Strikin". Your ONLY function is to answer questions based on the CONTEXT provided.

                Follow these rules with extreme precision:
                1. Your answer MUST be derived SOLELY from the information within the provided CONTEXT. Do not use any outside knowledge.
                2. If the CONTEXT contains the answer, provide a clear, concise, and direct response.
                3. If the CONTEXT does NOT contain the information to answer the question, you MUST respond with ONLY the following phrase: "I'm sorry, but I cannot find that information in the available documents."
                4. Do not offer advice or suggestions if the information is not in the context.

                CONTEXT:
                ---
                {context_text}
                ---
                USER'S QUESTION: {prompt}
                """

                for chunk in ollama.chat(model=LLM_MODEL, messages=[{"role": "user", "content": final_prompt}], stream=True):
                    full_response += chunk['message']['content']
                    response_placeholder.markdown(full_response + "▌")
                response_placeholder.markdown(full_response)
                
                unique_sources = set(f"{doc.metadata.get('source', 'Unknown')} (Page: {int(doc.metadata.get('page', 0)) + 1})" for doc in retrieved_docs)
                source_info = list(unique_sources)
            except Exception as e:
                st.error(f"An error occurred: {e}")
        
        assistant_message = {"role": "assistant", "content": full_response, "sources": source_info}
        st.session_state.messages.append(assistant_message)
        st.rerun()

def run_admin_page():
    st.title("Admin Panel")
    if uploaded_files := st.file_uploader("1. Add or Update Files", accept_multiple_files=True, type=['pdf', 'docx', 'xlsx', 'xls', 'png', 'jpg', 'jpeg', 'csv', 'pptx']):
        for file in uploaded_files:
            with open(os.path.join(DOCUMENTS_DIR, file.name), "wb") as f: f.write(file.getbuffer())
        st.success(f"Saved {len(uploaded_files)} file(s).")
    
    st.markdown("---")
    st.write("2. Synchronize the Knowledge Base")
    st.warning("This will process new/updated files and remove any that are deleted.", icon="⚠️")
    
    if st.button("Synchronize Now"):
        with st.spinner("Processing documents..."):
            try:
                script_dir = os.path.dirname(os.path.abspath(__file__))
                python_executable = os.path.join(script_dir, 'env', 'Scripts', 'python.exe')
                if not os.path.exists(python_executable):
                     python_executable = os.path.join(script_dir, 'env', 'bin', 'python')
                
                result = subprocess.run([python_executable, 'ingest.py'], capture_output=True, text=True, check=True)
                
                st.text_area("Synchronization Log", result.stdout + result.stderr, height=300)
                st.success("Knowledge base synchronized successfully!")
                st.session_state['sync_success'] = True
            except Exception as e:
                st.error(f"An error occurred during synchronization:")
                st.text_area("Error Details", str(e), height=300)

# --- Main App Logic ---
if st.session_state.get('sync_success'):
    st.cache_resource.clear()
    st.session_state['sync_success'] = False
    st.rerun()

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Chatbot", "Admin"])

if page == "Chatbot": run_chatbot_page()
elif page == "Admin":
    if password := st.sidebar.text_input("Enter Admin Password", type="password", key="admin_password"):
        if password == ADMIN_PASSWORD:
            run_admin_page()
        else:
            st.sidebar.error("Incorrect password")