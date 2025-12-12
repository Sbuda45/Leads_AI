# 🚀 SmartLead: AI-Powered Lead Summarizer

An open-source Python application that automatically summarizes customer emails, detects sentiment, and extracts important entities (name, company, product interest) using **local open-source AI models**—meaning **no paid APIs required**.

SmartLead simulates real business workflows like Salesforce/CRM lead enrichment without using restricted platforms.

---

## ✨ Features

- ✅ **Extract Lead Information**: Automatically extracts name, email, and company from raw text
- ✅ **AI Summarization**: Summarizes lead messages using local LLM models (Transformers or Ollama)
- ✅ **Sentiment Analysis**: Detects sentiment (positive, neutral, negative) using local models
- ✅ **Lead Classification**: Classifies leads into categories (sales, support, partnership, pricing)
- ✅ **Database Storage**: Saves all processed leads to SQLite database
- ✅ **Web Dashboard**: Beautiful Streamlit UI for viewing and managing leads

---

## 🧠 AI / CS Concepts Covered

This project demonstrates:

### Artificial Intelligence / Data Science
- **NLP Preprocessing**: Text cleaning and normalization
- **Summarization**: Using local open-source LLM models (BART, LLaMA, etc.)
- **Inference Optimization**: Efficient model loading and inference
- **Sentiment Analysis**: ML-based and rule-based sentiment detection
- **Text Classification**: Pattern-based and ML-based categorization

### Computer Science
- **Databases**: SQLite schema design, indexing, and query optimization
- **File Handling**: JSON parsing, data import/export
- **Backend Architecture**: Modular software design, separation of concerns
- **Error Handling & Logging**: Comprehensive error handling and logging
- **API Design**: Clean interfaces between components

### Cloud Concepts
Even without paying:
- **OCI Object Storage** (free tier)
- **OCI Functions** (free tier)
- **OCI Data Science Notebooks** (free tier)

---

## 🛠️ Tech Stack

- **Python 3.8+**
- **Transformers** (HuggingFace) - For local LLM inference
- **Ollama** - Alternative local LLM runtime
- **SQLite** - Lightweight database
- **Streamlit** - Web dashboard UI
- **pandas** - Data analysis and statistics

---

## 📚 Learning Outcomes

This project helped me apply concepts from:

### Oracle Certifications
- **OCI Data Science Professional**: Workflow design, data pipelines, model deployment
- **OCI Generative AI Professional**: Prompt engineering, model tuning, local inference
- **OCI Foundations**: Architecture design, resource management

### Aviatrix – Multicloud Security Associate
- Secure handling of data
- Principle of least privilege
- Data privacy in AI applications

### Lean Six Sigma Yellow Belt
- Process optimization (DMAIC methodology)
- Workflow design and efficiency
- Quality assurance in data processing

### Securiti AI Governance
- Responsible AI practices
- Data privacy handling
- Ethical AI usage

### BSc Computer Science & Informatics
- Algorithms & data structures
- Database design and optimization
- Systems design and architecture
- Python development best practices

---

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download this repository**
   ```bash
   cd Leads_Summarizer
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download models** (first run will download automatically)
   - The first time you run the app, models will be downloaded automatically
   - For Transformers: Models are cached in `~/.cache/huggingface/`
   - For Ollama: Install Ollama separately and pull models: `ollama pull llama2`

---

## 🚀 Usage

### Command Line Interface

#### Process a single lead interactively:
```bash
python -m src.app
```

#### Process leads from a JSON file:
```bash
python -m src.app --input data/sample_leads.json
```

#### Use Ollama instead of Transformers:
```bash
python -m src.app --model-type ollama --model-name llama2
```

#### Custom database path:
```bash
python -m src.app --db custom/path/leads.db
```

### Web Dashboard

Launch the Streamlit dashboard:
```bash
streamlit run ui/dashboard.py
```

Then open your browser to `http://localhost:8501`

### Python API

```python
from src.app import SmartLeadApp

# Initialize the app
app = SmartLeadApp(
    db_path="data/leads.db",
    model_type="transformers",  # or "ollama"
    model_name="facebook/bart-large-cnn"  # optional
)

# Process a single lead
result = app.process_lead("""
Hi, I'm John Smith from TechCorp.
I'm interested in your enterprise plan.
Please send pricing information.
""")

print(f"Lead ID: {result['id']}")
print(f"Name: {result['name']}")
print(f"Email: {result['email']}")
print(f"Company: {result['company']}")
print(f"Summary: {result['summary']}")
print(f"Sentiment: {result['sentiment']}")
print(f"Category: {result['category']}")

# Process multiple leads from file
app.process_leads_from_file("data/sample_leads.json")

# Get all leads
all_leads = app.get_all_leads()

# Get statistics
stats = app.get_statistics()
print(stats)

# Close when done
app.close()
```

---

## 📁 Project Structure

```
Leads_Summarizer/
│
├── data/
│   ├── sample_leads.json      # Sample lead data
│   └── leads.db               # SQLite database (created automatically)
│
├── models/                     # Local model storage (optional)
│   └── local_llm/             # Downloaded models
│
├── src/
│   ├── __init__.py
│   ├── app.py                 # Main application orchestrator
│   ├── database.py            # SQLite database operations
│   ├── extractor.py           # Lead information extraction
│   ├── summarizer.py          # LLM-based summarization
│   ├── sentiment.py           # Sentiment analysis
│   └── classifier.py          # Lead classification
│
├── ui/
│   └── dashboard.py           # Streamlit web dashboard
│
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## 🔧 Configuration

### Model Selection

**Transformers (Default)**:
- Fast setup, works out of the box
- Models: `facebook/bart-large-cnn`, `google/flan-t5-base`, etc.
- Requires: `transformers`, `torch`

**Ollama**:
- Better for larger models (LLaMA, Mistral)
- Requires: Install Ollama separately, then `pip install ollama`
- Models: `llama2`, `mistral`, `codellama`, etc.

### Database

The SQLite database is created automatically at `data/leads.db`. You can specify a custom path when initializing the app.

---

## 📊 Example Output

```json
{
  "id": 1,
  "raw_text": "Hi, I'm John Smith from TechCorp...",
  "name": "John Smith",
  "email": "john.smith@techcorp.com",
  "company": "TechCorp",
  "summary": "John Smith from TechCorp is interested in the enterprise plan and requests pricing information.",
  "sentiment": "positive",
  "category": "sales",
  "created_at": "2024-01-15 10:30:00",
  "metadata": {
    "sentiment_confidence": 0.85,
    "category_confidence": 0.92
  }
}
```

---

## 🧪 Testing

Run the sample leads to test the system:
```bash
python -m src.app --input data/sample_leads.json
```

Then view results in the dashboard:
```bash
streamlit run ui/dashboard.py
```

---

## 🎯 Stretch Features (Future Enhancements)

- 🤖 **Train a lightweight classifier** on your own dataset (
- 🔐 **Add privacy compliance checks** (GDPR, CCPA)
- 🛡️ **Add security scanning**
- 📊 **Enhanced analytics dashboard** using pandas and matplotlib
- 🔄 **Batch processing** with progress tracking
- 📧 **Email integration** for automatic lead ingestion
- 🌐 **REST API** using FastAPI
- 🐳 **Docker containerization**
- ☁️ **Cloud deployment** scripts (OCI, AWS, Azure)

---

## 🤝 Contributing

This is a learning project, but contributions are welcome! Areas for improvement:
- Better extraction patterns
- Additional model support
- Performance optimizations
- UI/UX enhancements
- Documentation improvements

---

## 📝 License

This project is open-source and available for educational purposes.

---

## 🙏 Acknowledgments

- HuggingFace for the Transformers library and model hub
- Ollama for local LLM runtime
- Streamlit for the dashboard framework
- The open-source AI community for amazing models

---

## 📧 Contact

For questions or feedback, please open an issue on the repository.

---

**Built with ❤️ for learning and demonstrating AI/ML and software engineering skills.**


