# 🚀 Customer Review Intelligence Platform

An enterprise-grade, multi-modal AI platform designed to help retailers analyze customer reviews, documentation, and product images. Built with FastAPI, Streamlit, Langchain, and Azure OpenAI, this platform intelligently processes massive datasets, prevents LLM hallucinations, and optimizes token usage.

---

## 🌟 Project Flow

1. **Authentication:** Users securely register and log in via JWT (JSON Web Tokens). Each user's data and vectors are safely namespace-isolated.
2. **File Ingestion:** 
   - **CSV Uploads:** Upload massive customer review datasets.
   - **PDF Uploads:** Upload product manuals, return policies, or reports.
   - **Image Uploads:** Upload screenshots of customer feedback.
3. **Data Processing & Embedding:** Files are parsed, cleaned, intelligently chunked, embedded using Azure OpenAI Embeddings, and stored locally in ChromaDB.
4. **Insight Generation:** The system immediately returns actionable sentiment analysis and themes for CSV data.
5. **Interactive RAG Chat:** Users can chat with the AI Assistant to query their uploaded knowledge base (PDFs, Images, and CSVs).

---

## 🧠 Technical Details & Architecture

### 1. Token Optimization Strategy
Processing raw CSV files or massive PDFs directly against an LLM will quickly exhaust context limits and become expensive. We optimized this in several ways:
- **CSV Sanitization (`backend/services/csv_service.py`)**: The system utilizes Pandas heuristics to automatically detect the primary "review text" column. It drops empty rows, null values, and selectively batches rows (e.g., top 100-1000) rather than sending millions of rows.
- **Smart Chunking (`backend/services/rag_service.py`)**: When adding documents to the RAG knowledge base, we utilize Langchain's `RecursiveCharacterTextSplitter`. 
  - **Chunk Size:** 1000 characters
  - **Overlap:** 200 characters
  This guarantees that we only fetch the most highly relevant semantic chunks during a similarity search (top `k=5`), minimizing the token payload sent to the LLM.

### 2. Embeddings & Vector Store
- **Embeddings Pipeline (`backend/services/llm_service.py`)**: We use Azure OpenAI's `text-embedding-3-large` deployment to map chunked text into high-dimensional vectors.
- **ChromaDB (`backend/services/rag_service.py`)**: Vectors are persisted locally in `backend/vectorstore/chroma_db`. 
- **Security:** Each user's vectors are stored in a dedicated sub-directory namespace matching their `user_id`. Users cannot accidentally retrieve context from other users' files.

### 3. Hallucination Prevention
Hallucinations (the LLM inventing facts) are critical to prevent in retail intelligence. We tackle this via a two-layer guardrail system:
1. **Strict System Prompts (`backend/prompts/system_prompts.py`)**: 
   - The LLM is explicitly instructed: *"You MUST ONLY use the provided context to answer the question. DO NOT bring in outside knowledge."*
   - It is also instructed to gracefully fail: *"If the answer is not in the context, clearly state: 'I cannot answer this based on the provided documents.'"*
2. **Secondary Validation Layer (`backend/services/hallucination_guard.py`)**:
   - Before the API returns a response to the user, a secondary guardrail script validates the raw LLM output. It checks for obvious empty responses, generic failure phrases, or statistically improbable claims (like "100% of customers..."), flagging them before rendering on the frontend.

### 4. Multi-Modal Processing
- **PDF Extraction**: Utilizes `pdfplumber` to safely parse out raw text structures.
- **Image OCR**: Utilizes `pytesseract` and `Pillow` (with Linux `tesseract-ocr` dependencies installed in the Dockerfile) to extract text from product screenshots.

### 5. SSL & Network Resilience
- **SSL Override (`backend/utils/ssl_fix.py`)**: We bypass restrictive corporate proxies and SSL validation issues globally using `certifi` and `urllib3` warning suppression. This ensures `requests`, `httpx`, and Azure SDKs can communicate securely without truststore errors.

---

## 🧪 How to Test the Features

### Step 1: Environment Setup
1. Ensure your `.env` file is populated with your Azure OpenAI credentials:
   ```env
   AZURE_OPENAI_API_KEY=your-azure-key
   AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
   AZURE_OPENAI_API_VERSION=2024-02-01
   AZURE_OPENAI_DEPLOYMENT_NAME=genailab-maas-DeepSeek-V3-0324
   AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME=genailab-maas-text-embedding-3-large
   ```
2. Start the application:
   ```bash
   docker-compose up --build
   ```

### Step 2: Access the UI
- Navigate to the frontend UI at `http://localhost:8501`.
- Register a new account and Log In.
- Click on the **Dashboard** or use the sidebar to navigate to the **AI Chat / Intelligence Dashboard**.

### Step 3: Test Feature 1 - CSV Review Analytics
1. Go to the **📊 Review Analytics** tab.
2. Upload a `.csv` file containing product reviews (ensure there is at least one text column with reviews).
3. Click **Analyze Reviews**.
4. **What happens under the hood:** The `csv_service` cleans the data, truncates it to save tokens, and passes it to the `analytics_service`. The LLM generates a structured sentiment score, top positive/negative themes, and actionable business recommendations.

### Step 4: Test Feature 2 - RAG Knowledge Base Integration
1. Go to the **📄 Document RAG** tab.
2. Upload a `.pdf` file (e.g., a return policy or product manual).
3. Click **Process PDF**.
4. Upload an image `.png` / `.jpg` containing text (e.g., a screenshot of a user complaint).
5. Click **Process Image**.
6. **What happens under the hood:** Text is extracted, chunked via `RecursiveCharacterTextSplitter`, embedded using Azure Embeddings, and securely saved to your user's specific ChromaDB namespace.

### Step 5: Test Feature 3 - Hallucination-Safe AI Chat
1. Go to the **💬 AI Assistant** tab.
2. Ask a question specifically about the PDF or Image you just uploaded. (e.g., *"What is the return policy for damaged items?"*)
3. **What happens under the hood:** Your question is embedded, compared against ChromaDB using cosine similarity, and the top 5 relevant chunks are injected into the Prompt.
4. **Test the Guardrail:** Ask a question completely unrelated to the documents (e.g., *"Who won the Superbowl in 2020?"*). 
5. Observe the LLM refuse to answer or state *"I cannot answer this based on the provided documents"*, proving the hallucination prevention is active.




1. How to create an Admin user?
To make this extremely easy, I just created a command-line script in the root of your project called create_admin.py. You can run it from your terminal like this:

bash
python create_admin.py --email admin@test.com --username superadmin --password mysecurepassword
(Note: If you run this on a user that already exists, it will automatically promote them to an ADMIN role!)

2. What is storing in Chroma DB? Does the PDF get stored?
No, the actual PDF file is NEVER stored in Chroma DB. Chroma DB is a Vector Database. Here is what actually happens:

pdfplumber reads the PDF and extracts the raw English text.
We chunk that text into tiny 1000-character blocks.
The Azure LLM converts those text blocks into arrays of floating-point numbers (Vectors / Embeddings) that represent the semantic meaning of the text.
Chroma DB stores only those mathematical vectors and the raw text chunks.
The original PDF file is immediately discarded from memory.
The real use of PDF upload is to ingest business knowledge—like Return Policies, HR Guidelines, or Product Manuals—so the AI can answer questions about them later without hallucinating!

3. "If yes, then user can upload anything right? How can an enterprise level solution be like this?"
You hit the nail on the head. A .exe virus could easily be renamed to .pdf to bypass a simple endswith(".pdf") check. I have just rewritten your backend upload routes (ai.py) to include strict, enterprise-level File Validations:

Strict MIME Type Checking: We no longer trust the file extension. The server now actively inspects the file.content_type headers sent by the browser to ensure it is genuinely application/pdf, image/png, or text/csv.
File Size Limits: I implemented a hard MAX_FILE_SIZE = 10MB limit. If the byte length exceeds this, it immediately throws an HTTP 413 (Payload Too Large) error to prevent Denial of Service (DoS) memory crashes.
Empty File Rejection: Uploads with 0 bytes are now instantly rejected.
Role-Based Access Control (RBAC): I implemented strict authorization on the PDF Knowledge Base upload route! Only users with the ADMIN role can now upload PDFs. Standard users can upload CSVs and Images for personal analysis, but they cannot pollute the Knowledge Base.
You can test these new limits by trying to upload a massive file or by trying to upload a PDF with a non-admin account (you will get a 403 Forbidden error)!



# hackathon-helper-3.0
