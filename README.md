# 🤖 Customized Chat Bot

A powerful document-based chatbot that can be trained on company documents and provides intelligent Q&A capabilities using local LLM models. This chatbot answers questions based on your knowledge base and clearly indicates when information is not found.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Use Cases](#use-cases)
- [Features](#features)
- [System Architecture](#system-architecture)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

**Customized Chat Bot** is an intelligent Q&A system built for enterprises that want to leverage their internal documentation. The bot ingests various document formats (PDF, DOCX, XLSX, CSV, Images), creates vector embeddings, and enables users to query information in a conversational manner.

**Key Technology Stack:**
- **Framework:** Streamlit (Web UI)
- **LLM:** Ollama with Llama3 model
- **Vector Database:** ChromaDB
- **Embeddings:** Ollama Embeddings (Local)
- **Document Processing:** LangChain

---

## 💼 Use Cases

### 1. **Employee Onboarding**
   - Train the bot on company policies, procedures, and guidelines
   - New employees can quickly find answers to common questions
   - Reduce HR support ticket volume

### 2. **Internal Knowledge Management**
   - Centralize company documentation and best practices
   - Employees across departments can access company knowledge
   - Maintain a single source of truth

### 3. **Customer Support**
   - Train on product documentation and FAQs
   - Support team can use it as a reference tool
   - Improve response time and consistency

### 4. **Compliance & Policy Reference**
   - Document compliance requirements and policies
   - Ensure uniform interpretation of company policies
   - Audit trail of knowledge base queries

### 5. **Project Documentation**
   - Store technical documentation, architecture decisions, and guidelines
   - Developers can quickly reference project knowledge
   - Reduce context-switching time

### 6. **Training & Learning**
   - Create interactive learning experiences from course materials
   - Students/trainees can ask questions about content
   - Support adaptive learning

---

## ✨ Features

### Core Capabilities
- ✅ **Multi-Format Document Support:** PDF, DOCX, XLSX, XLS, CSV, PNG, JPG, JPEG, PPTX
- ✅ **OCR Integration:** Automatic text extraction from images using Tesseract
- ✅ **Vector Embeddings:** Local embeddings generation without external API calls
- ✅ **Semantic Search:** Find relevant documents based on meaning, not just keywords
- ✅ **Context-Aware Responses:** Responses strictly based on provided context
- ✅ **Source Tracking:** Know exactly which documents your answers came from
- ✅ **Admin Panel:** Easy file upload and knowledge base synchronization
- ✅ **Password Protection:** Secure admin access with authentication
- ✅ **Real-time Processing:** Streaming responses for better UX
- ✅ **Persistent Storage:** Vector database persists across sessions

### User Interface
- 🎨 Clean and intuitive Streamlit web interface
- 📱 Responsive design
- 🔐 Role-based access (Public Chatbot + Admin Panel)
- 💬 Conversation history within session

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    STREAMLIT WEB UI                         │
│  ┌────────────────────┐           ┌─────────────────────┐  │
│  │   Chatbot Page     │           │    Admin Panel      │  │
│  │  - Ask Questions   │           │  - Upload Files     │  │
│  │  - View Sources    │           │  - Sync Knowledge   │  │
│  │  - Chat History    │           │  - View Logs        │  │
│  └────────────────────┘           └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                  APPLICATION LAYER (app.py)                 │
│  - Chat Interface Logic                                     │
│  - Query Refinement                                         │
│  - Response Generation                                      │
│  - Admin Operations                                         │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│               VECTOR DATABASE & RETRIEVAL                   │
│  ┌────────────────────┐           ┌─────────────────────┐  │
│  │   ChromaDB         │           │ Ollama Embeddings   │  │
│  │  (Persistent)      │           │  (Local LLM)        │  │
│  │  - Vector Store    │◄──────────│  - Query Vectors    │  │
│  │  - Collections     │           │  - Doc Vectors      │  │
│  └────────────────────┘           └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│          DOCUMENT INGESTION & PROCESSING (ingest.py)        │
│  ┌────────────────────┐           ┌─────────────────────┐  │
│  │  Document Loaders  │           │  Text Splitters     │  │
│  │  - PyPDFLoader     │───────────│  - Recursive Split  │  │
│  │  - Docx2txtLoader  │           │  - Chunk Size: 800  │  │
│  │  - ExcelLoader     │           │  - Overlap: 150     │  │
│  │  - CSV Processor   │           │                     │  │
│  │  - OCR (Images)    │           └─────────────────────┘  │
│  └────────────────────┘                     ↓              │
│                                    ┌─────────────────────┐  │
│                                    │   Batch Processing  │  │
│                                    │   (Size: 100)       │  │
│                                    └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                   LOCAL FILE SYSTEM                         │
│  /documents/ ──────────► (Document Storage)                 │
│  /chroma_db/ ──────────► (Vector DB Storage)                │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

**Query Processing:**
1. User asks a question in the chatbot
2. Query is refined using LLM for better search terms
3. Vector search retrieves most relevant documents (top 12)
4. Context is constructed from retrieved documents
5. LLM generates response based only on context
6. Sources are displayed to user

**Document Ingestion:**
1. Admin uploads documents via upload widget
2. Files are saved to `/documents/` folder
3. Admin clicks "Synchronize Now"
4. `ingest.py` script processes all documents:
   - Loads documents based on file type
   - Splits into chunks (size: 800, overlap: 150)
   - Generates embeddings for each chunk
   - Stores in ChromaDB collection
5. Knowledge base is ready for queries

---

## 📦 Prerequisites

### System Requirements
- **Python 3.8+**
- **8GB+ RAM** (recommended for smooth LLM operations)
- **Disk Space:** 5GB+ for models and vector database
- **OS:** Windows, macOS, or Linux

### Software Requirements
- **Ollama** (with Llama3 model)
- **Tesseract OCR** (for image text extraction)
- **pip** (Python package manager)

### Installation of Prerequisites

#### Install Ollama
1. Download from [ollama.ai](https://ollama.ai)
2. Install and start the Ollama service
3. Pull Llama3 model:
   ```bash
   ollama pull llama3
   ```

#### Install Tesseract OCR (Windows)
1. Download installer from [GitHub Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
2. Run installer (default path: `C:\Program Files\Tesseract-OCR`)
3. The code is configured to use this default path

#### Install Tesseract OCR (Linux)
```bash
sudo apt-get install tesseract-ocr
```

#### Install Tesseract OCR (macOS)
```bash
brew install tesseract
```

---

## 🚀 Installation & Setup

### Step 1: Clone the Repository
```bash
git clone https://github.com/PJDEEPESH/Customized-Chat-Bot.git
cd Customized-Chat-Bot
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv env
env\Scripts\activate

# macOS/Linux
python3 -m venv env
source env/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Update Configuration
Edit `config.py` and update the admin password:
```python
# config.py
ADMIN_PASSWORD = "your-secure-password"
```

### Step 5: Create Documents Directory
```bash
mkdir documents
```

### Step 6: Verify Tesseract Path (Windows Only)
Edit `ingest.py` and verify the Tesseract path matches your installation:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Step 7: Start the Application
```bash
streamlit run app.py
```

The application will open at `http://localhost:8501`

---

## ⚙️ Configuration

### Main Configuration Files

#### `config.py`
```python
ADMIN_PASSWORD = "Deepu@123"  # Change this to a secure password
```

#### `app.py` - Application Settings
```python
LLM_MODEL = "llama3"                    # LLM model name
DB_PATH = "chroma_db"                   # Vector database path
COLLECTION_NAME = "company_knowledge"   # ChromaDB collection name
DOCUMENTS_DIR = "documents"             # Documents folder
```

#### `ingest.py` - Ingestion Settings
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
DATA_PATH = "documents"         # Source documents folder
DB_PATH = "chroma_db"           # Vector database path
CHUNK_SIZE = 800                # Text chunk size
CHUNK_OVERLAP = 150             # Chunk overlap for context
LLM_MODEL = "llama3"            # LLM for embeddings
```

### Environment Requirements
- **Ollama Server:** Must be running (default: localhost:11434)
- **Memory:** At least 4GB available for LLM
- **Storage:** 2GB for vector database + document space

---

## 📖 Usage

### For End Users (Chatbot Page)

1. **Open Application**
   - Navigate to `http://localhost:8501`
   - You see the "Chatbot" page by default

2. **Ask Questions**
   - Type your question in the chat input box
   - Example: "What is our company's vacation policy?"

3. **View Responses**
   - Bot responds with information from knowledge base
   - If information not found, bot says: "I'm sorry, but I cannot find that information in the available documents."

4. **View Sources**
   - Click "View Sources" expander
   - See which documents the answer came from
   - View page numbers for reference

### For Admins (Admin Panel)

1. **Access Admin Panel**
   - Click "Admin" in sidebar navigation
   - Enter admin password

2. **Upload Documents**
   - Click "Add or Update Files"
   - Select multiple documents (PDF, DOCX, XLSX, etc.)
   - Documents are saved to `/documents/` folder

3. **Synchronize Knowledge Base**
   - Click "Synchronize Now"
   - System processes all documents
   - Creates/updates vector embeddings
   - Displays processing log

4. **Monitor Progress**
   - View logs showing:
     - Files being processed
     - Number of chunks created
     - Any errors encountered
   - Check total chunks stored at end

---

## 📁 Project Structure

```
Customized-Chat-Bot/
├── app.py                   # Main Streamlit application
├── ingest.py               # Document ingestion & processing
├── config.py               # Configuration & credentials
├── requirements.txt        # Python dependencies
├── documents/              # User-uploaded documents (auto-created)
├── chroma_db/              # Vector database (auto-created)
├── env/                    # Virtual environment
└── README.md               # This file
```

### File Descriptions

| File | Purpose |
|------|---------|
| `app.py` | Main application with Chatbot UI and Admin Panel |
| `ingest.py` | Document loading, chunking, and embedding generation |
| `config.py` | Configuration constants and credentials |
| `requirements.txt` | All Python package dependencies |
| `/documents/` | Storage for uploaded documents |
| `/chroma_db/` | Persistent vector database storage |

---

## 🔧 Troubleshooting

### Issue: "Knowledge base is empty. Please use the Admin page to process documents."

**Solution:**
1. Go to Admin page and upload documents
2. Click "Synchronize Now"
3. Wait for completion
4. Return to Chatbot page

### Issue: Tesseract Not Found (Windows)

**Solution:**
1. Download Tesseract from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
2. Install to default location: `C:\Program Files\Tesseract-OCR\`
3. Or update path in `ingest.py` line 13

### Issue: Ollama Model Not Found

**Solution:**
```bash
# Start Ollama service
ollama serve

# In another terminal, pull the model
ollama pull llama3
```

### Issue: Out of Memory Error

**Solution:**
1. Close other applications
2. Reduce `CHUNK_SIZE` in `ingest.py` (try 500 instead of 800)
3. Reduce `search_kwargs={"k": 12}` in `app.py` (retrieve fewer documents)
4. Increase system RAM or reduce document size

### Issue: Documents Not Processing

**Solution:**
1. Check file formats are supported: PDF, DOCX, XLSX, CSV, PNG, JPG, JPEG, PPTX
2. Ensure files are not corrupted
3. Check `ingest.py` output for specific error messages
4. Verify Tesseract is installed for image files

### Issue: Slow Response Time

**Solution:**
1. Reduce number of retrieved documents (change `k` parameter in app.py)
2. Reduce chunk size in `ingest.py`
3. Ensure Ollama model is fully loaded
4. Close other memory-intensive applications

### Issue: Admin Password Not Working

**Solution:**
1. Check password in `config.py`
2. Ensure no extra spaces in password
3. Verify password matches exactly (case-sensitive)

---

## 🔐 Security Notes

### Important Considerations
1. **Change Default Password:** Always update the admin password in `config.py`
2. **Local Deployment:** Designed for internal/local use only
3. **No External APIs:** All processing is local (privacy-friendly)
4. **Data Storage:** Ensure `/documents/` and `/chroma_db/` folders are properly backed up
5. **Access Control:** Deploy behind authentication system for production use

---

## 📊 Performance Metrics

- **Typical Query Time:** 2-5 seconds (including LLM response time)
- **Document Processing:** ~10-20 documents per minute (depends on size)
- **Vector DB Size:** ~1KB per chunk
- **Memory Usage:** ~2-4GB with Ollama running

---

## 🛠️ Advanced Configuration

### Changing LLM Model
1. Pull a different Ollama model:
   ```bash
   ollama pull mistral
   ```
2. Update in `app.py` and `ingest.py`:
   ```python
   LLM_MODEL = "mistral"
   ```

### Adjusting Chunk Parameters
Edit `ingest.py` to optimize for your documents:
```python
CHUNK_SIZE = 1000        # Larger for longer documents
CHUNK_OVERLAP = 200      # Higher overlap for better context
```

### Retrieving More/Fewer Documents
Edit `app.py` search parameters:
```python
return vector_store.as_retriever(search_kwargs={"k": 20})  # Increase k
```

---

## 📝 Example Queries

Try these queries with sample company documents:

1. "What are our company benefits?"
2. "How do I request time off?"
3. "What is the dress code policy?"
4. "How do I submit an expense report?"
5. "What training programs are available?"
6. "Who is my department manager?"

---

## 🤝 Contributing

To improve this project:
1. Test with different document types
2. Report bugs with specific error messages
3. Suggest feature improvements
4. Optimize performance bottlenecks

---

## 📄 License

This project is private and proprietary. All rights reserved.

---

## 📞 Support

For issues or questions:
1. Check the **Troubleshooting** section above
2. Review `ingest.py` and `app.py` logs
3. Verify all prerequisites are installed
4. Contact project maintainer

---

## 🎓 Further Enhancements

Potential future features:
- Multi-user support with database backend
- Document versioning and history
- Advanced search filters
- Query analytics and logging
- Integration with external knowledge bases
- Support for more LLM models
- Streaming document uploads
- Scheduled automated ingestion
- API endpoint for programmatic access

---

## 🙏 Acknowledgments

Built with:
- **Streamlit** - Interactive web framework
- **LangChain** - LLM framework
- **ChromaDB** - Vector database
- **Ollama** - Local LLM inference
- **Tesseract** - OCR processing

---

**Last Updated:** December 27, 2025  
**Version:** 1.0.0
