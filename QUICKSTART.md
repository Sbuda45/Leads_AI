# Quick Start Guide

Get SmartLead up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: The first time you run the app, it will download AI models (this may take a few minutes and requires ~2-3GB of disk space).

## Step 2: Run the Dashboard

**Option A: Using the quick start script**
```bash
python run.py
```

**Option B: Direct Streamlit command**
```bash
streamlit run ui/dashboard.py
```

The dashboard will open automatically in your browser at `http://localhost:8501`

## Step 3: Process Your First Lead

1. In the dashboard sidebar, click "Initialize App"
2. Enter some lead text in the "Process New Lead" form
3. Click "Process Lead"
4. View the results in the "All Leads" tab!

## Alternative: Command Line Usage

### Process sample leads:
```bash
python -m src.app --input data/sample_leads.json
```

### Interactive mode:
```bash
python -m src.app
```

Then type or paste lead text and press Enter twice to process.

## Troubleshooting

### "transformers not found"
```bash
pip install transformers torch
```

### "Model download is slow"
- First-time model downloads can take 5-10 minutes
- Models are cached, so subsequent runs are faster
- Consider using Ollama for faster local inference

### "Out of memory errors"
- Use a smaller model: `--model-name google/flan-t5-small`
- Or use Ollama with a quantized model

### Database errors
- Ensure the `data/` directory exists and is writable
- The database is created automatically on first run

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the sample leads in `data/sample_leads.json`
- Customize the models and settings in the dashboard
- Check out the code in `src/` to understand the architecture

Happy lead processing! 🚀


