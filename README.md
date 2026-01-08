# ⚖️ NyayaDeep - Crack Cases, Not Your Brain!

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.0+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**Your AI-Powered Legal Research Assistant for Indian Case Law**

[Features](#-features) • [Tech Stack](#-tech-stack) • [Installation](#-installation) • [Usage](#-usage) • [Contributing](#-contributing)

</div>

---

## 📑 Table of Contents

- [Introduction](#-introduction)
- [Tech Stack](#-tech-stack)
- [Features](#-features)
- [How It Works](#-how-it-works)
- [Installation](#-installation)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [API Configuration](#-api-configuration)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Introduction

**NyayaDeep** is an intelligent **Legal Case Retrieval System** built using **Retrieval-Augmented Generation (RAG)** architecture. It revolutionizes legal research by enabling lawyers, law students, and legal professionals to:

✅ **Search Indian legal cases** from the Indian Kanoon database  
✅ **Get AI-powered summaries** in simple, layman-friendly language  
✅ **Ask contextual questions** about specific cases using GPT-4  
✅ **Semantic search** through legal documents using vector embeddings  
✅ **Save time** with intelligent document processing and analysis  

Whether you're researching precedents, analyzing judgments, or studying case law, NyayaDeep makes legal research **faster, smarter, and more accessible**.

---

## 🛠️ Tech Stack

### **Frontend & UI**
- 🎨 **Streamlit** - Interactive web interface
- 🖼️ **HTML/CSS** - Custom styling

### **Backend & Processing**
- 🐍 **Python 3.8+** - Core programming language
- 🔍 **Indian Kanoon API** - Legal case database access
- 🧹 **BeautifulSoup4** - HTML parsing and document cleaning
- 📊 **NLTK** - Natural language processing and text summarization

### **AI & Machine Learning**
- 🤖 **OpenAI GPT-4** - Context-aware response generation
- 🔢 **OpenAI text-embedding-3-large** - Vector embeddings for semantic search
- 📐 **NumPy** - Numerical computations
- 🎯 **Scikit-learn** - Cosine similarity calculations

### **Data Management**
- 💾 **JSON** - Document storage format
- 📁 **File System** - Organized directory structure
- 🔐 **python-dotenv** - Environment variable management

### **API & Communication**
- 🌐 **HTTP Client** - API request handling
- 📡 **Requests** - HTTP library for API calls

---

## ✨ Features

### 🔎 **Advanced Case Search**
- Search by **petitioner name** or **case title**
- Filter by **State/UT** across all Indian jurisdictions
- Date-based filtering (Day, Month, Year)
- Powered by **Indian Kanoon's** comprehensive legal database

### 📄 **Intelligent Document Processing**
- Automatic case document **download** and **cleaning**
- Removes HTML tags, legal citations, and formatting artifacts
- Structured text organization for better readability

### 📝 **AI-Powered Summarization**
- Generate **concise summaries** of lengthy legal documents
- Uses **NLTK** for initial extraction + **GPT-4** for refinement
- Presents complex legal language in **simple, understandable terms**

### 🧠 **RAG-Based Q&A System**
- Ask **specific questions** about retrieved cases
- Uses **vector embeddings** for semantic understanding
- **GPT-4** generates accurate, context-aware answers
- Retrieves most relevant document chunks using **cosine similarity**

### 🎨 **User-Friendly Interface**
- Clean, intuitive **Streamlit** dashboard
- Sidebar filters for easy navigation
- Real-time processing status updates
- Session-based document storage

### 🚀 **Scalable Architecture**
- Multiprocessing support for parallel queries
- Retry logic for robust API handling
- Error handling and validation at every step

---

## 🔄 How It Works

```mermaid
graph LR
    A[User Input] --> B[Search Indian Kanoon API]
    B --> C[Download Case Document]
    C --> D[Clean & Structure Text]
    D --> E[Generate Embeddings]
    E --> F[User Query]
    F --> G[Find Relevant Chunks]
    G --> H[GPT-4 Response]
    H --> I[Display Answer]
```

### **User Flow:**

1️⃣ **Case Selection**  
   - User selects State/UT, date, and enters case name
   - System validates inputs

2️⃣ **Document Retrieval**  
   - Queries Indian Kanoon API with search parameters
   - Downloads top matching case document
   - Cleans and structures the text

3️⃣ **Summarization** (Optional)  
   - Extracts key points using NLP
   - Refines with GPT-4 for clarity

4️⃣ **Embedding Generation**  
   - Chunks document into manageable pieces
   - Creates vector embeddings for semantic search

5️⃣ **Interactive Q&A**  
   - User asks specific questions
   - System finds relevant context using cosine similarity
   - GPT-4 generates accurate, contextual answers

---

## 🚀 Installation

### **Prerequisites**
- Python 3.8 or higher
- Indian Kanoon API token
- OpenAI API key (for GPT-4 and embeddings)

### **Step 1: Clone the Repository**
```bash
git clone https://github.com/yourusername/nyayadeep.git
cd nyayadeep
```

### **Step 2: Install Dependencies**
```bash
pip install -r requirements.txt
```

### **Step 3: Configure Environment Variables**
Create a `.env` file in the project root:
```env
IKANOON_TOKEN=your_indian_kanoon_api_token
GITHUB_TOKEN_2=your_openai_gpt4_api_key
OPENAI_EMBEDDING_KEY_2=your_openai_embedding_api_key
```

### **Step 4: Download NLTK Data**
```python
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

---

## 💻 Usage

### **Run the Application**
```bash
streamlit run app.py
```

### **Access the Interface**
Open your browser and navigate to:
```
http://localhost:8501
```

### **Search for a Case**
1. Select **State/UT** from sidebar
2. Enter **Month** and **Year** (required)
3. Type **case name or petitioner** in search bar
4. Click **Search**

### **Generate Summary**
- After document loads, click **Generate Summary**
- Wait for AI-powered summary generation

### **Create Embeddings**
- Click **Generate Embeddings** to prepare for Q&A
- This enables semantic search capabilities

### **Ask Questions**
- Enter your question in the query box
- Click **Send Query**
- Receive context-aware answers powered by GPT-4

---

## 📂 Project Structure

```
Mini-main/
├── app.py                  # Main Streamlit application
├── ikapi.py               # Indian Kanoon API integration
├── merged.py              # Document processing pipeline
├── summary.py             # Summarization & RAG functions
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── .env                  # Environment variables (not in repo)
├── downloads/            # Downloaded case documents (JSON)
│   └── {user-id}/
│       └── {doc-id}.json
└── cleaned/              # Cleaned text files
    └── {user-id}/
        └── {doc-id}_cleaned.txt
```

---

## 🔑 API Configuration

### **Indian Kanoon API**
- **Base URL**: `api.indiankanoon.org`
- **Authentication**: Token-based
- **Endpoints Used**:
  - `/search/` - Search cases
  - `/doc/{id}/` - Retrieve document
  - `/docmeta/{id}/` - Get metadata

### **OpenAI APIs**
- **GPT-4**: Text generation and refinement
- **text-embedding-3-large**: Vector embeddings
- **Endpoint**: `https://models.inference.ai.azure.com`

---

## 🤝 Contributing

We welcome contributions from the community! Here's how you can help:

### **Ways to Contribute**

1. 🐛 **Report Bugs**  
   - Open an issue describing the bug
   - Include steps to reproduce

2. 💡 **Suggest Features**  
   - Share your ideas for improvements
   - Explain the use case

3. 🔧 **Submit Pull Requests**  
   - Fork the repository
   - Create a feature branch
   - Make your changes
   - Submit a PR with clear description

4. 📚 **Improve Documentation**  
   - Fix typos or clarify explanations
   - Add examples or tutorials

### **Development Setup**
```bash
# Fork and clone the repo
git clone https://github.com/yourusername/nyayadeep.git

# Create a new branch
git checkout -b feature/your-feature-name

# Make changes and commit
git add .
git commit -m "Add: your feature description"

# Push and create PR
git push origin feature/your-feature-name
```

### **Code Style**
- Follow PEP 8 guidelines
- Add comments for complex logic
- Write descriptive commit messages

---

## 📄 License

This project is licensed under the **MIT License** - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **Indian Kanoon** for providing comprehensive legal case database
- **OpenAI** for GPT-4 and embedding models
- **Streamlit** for the amazing web framework
- Legal professionals who inspired this project

---

## 📧 Contact

For questions, suggestions, or collaboration:
- 📧 Email: your.email@example.com
- 💼 LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)
- 🐦 Twitter: [@yourhandle](https://twitter.com/yourhandle)

---

<div align="center">

**Made with ❤️ for the Legal Community**

⭐ Star this repo if you find it helpful!

</div>
