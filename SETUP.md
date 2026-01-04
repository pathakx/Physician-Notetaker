# Quick Setup Guide - Physician Notetaker

## ⚡ Fast Setup (10 steps)

**Tested on:** Python 3.11.9  
**Platform:** Windows 11  
**Time Required:** ~10-15 minutes

---

## 📋 Installation Steps

Follow these commands **in this exact order**:

### Step 1: Navigate to Project
```bash
cd "B:\Project\SaaS\Physician Notetaker"
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```
⏱️ Takes ~30 seconds

### Step 3: Activate Virtual Environment
**Windows PowerShell:**
```bash
.\venv\Scripts\activate
```

**Windows Command Prompt:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

✅ You should see `(venv)` in your terminal

### Step 4: Install NumPy First
```bash
pip install numpy==1.26.4
```
⏱️ Takes ~1 minute  
**Why first?** Prevents compatibility issues with other packages

### Step 5: Upgrade Build Tools
```bash
pip install --upgrade pip setuptools wheel
```
⏱️ Takes ~30 seconds

### Step 6: Install spaCy
```bash
pip install spacy==3.6.1
```
⏱️ Takes ~1-2 minutes

### Step 7: Install scispaCy
```bash
pip install scispacy==0.5.3
```
⏱️ Takes ~30 seconds

### Step 8: Install Medical Model
```bash
pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.3/en_core_sci_md-0.5.3.tar.gz
```
⏱️ Takes ~2-3 minutes (downloads ~119MB)

### Step 9: Install Remaining Dependencies
```bash
pip install -r requirements.txt
```
⏱️ Takes ~5-10 minutes (downloads PyTorch, Transformers, etc.)

### Step 10: Run the Pipeline!
```bash
python main.py
```

🎉 **If you see the pipeline running, you're done!**

---

## ✅ Expected Output

When you run `python main.py`, you should see:

```
============================================================
   PHYSICIAN NOTETAKER - Medical Transcription Pipeline
============================================================
Initializing Medical Transcription Pipeline...
Loading NER extractor...
Loading summarizer...
Loading keyword extractor...
Loading sentiment analyzer...
Loading sentiment model: distilbert-base-uncased-finetuned-sst-2-english...
Model loaded successfully!
Loading SOAP generator...
Pipeline initialized successfully!

Input file: B:\Project\SaaS\Physician Notetaker\data\sample_transcript.txt
Output file: B:\Project\SaaS\Physician Notetaker\results\analysis_results.json

Processing transcript...
Segmented into 27 parts

1. Extracting medical entities...
2. Extracting keywords...
3. Generating summary...
4. Analyzing sentiment and intent...
5. Generating SOAP note...

Results saved to: B:\Project\SaaS\Physician Notetaker\results\analysis_results.json

[MEDICAL NLP SUMMARY]
... (results displayed here) ...

============================================================
✓ Processing Complete!
============================================================
```

---

## 🐛 Troubleshooting

### Issue: "python: command not found"
**Solution:** Python not in PATH. Add Python to your system PATH or use full path:
```bash
C:\Users\YourUsername\AppData\Local\Programs\Python\Python311\python.exe -m venv venv
```

### Issue: "numpy" errors during installation
**Solution:** That's why we install numpy first in Step 4!

### Issue: "pip: command not found"
**Solution:** Reinstall Python with "Add to PATH" option checked

### Issue: Medical model download fails
**Solution:** Check your internet connection and try again. The model is 119MB.

### Issue: "ModuleNotFoundError" when running
**Solution:** Make sure virtual environment is activated (you see `(venv)` in terminal)

---

## 📦 What Gets Installed

| Package | Version | Size | Purpose |
|---------|---------|------|---------|
| numpy | 1.26.4 | ~20MB | Numerical computing |
| spacy | 3.6.1 | ~50MB | NLP framework |
| scispacy | 0.5.3 | ~10MB | Medical NLP extension |
| en_core_sci_md | 0.5.3 | ~119MB | Medical language model |
| transformers | 4.57+ | ~500MB | HuggingFace models |
| torch | 2.9+ | ~2GB | Deep learning framework |
| scikit-learn | 1.8+ | ~40MB | Machine learning |
| pandas | 2.3+ | ~50MB | Data processing |
| jupyter | 1.1+ | ~100MB | Interactive notebooks |

**Total:** ~3GB

---

## ⚡ Quick Command Summary

Copy and paste these commands one by one:

```bash
# 1. Navigate
cd "B:\Project\SaaS\Physician Notetaker"

# 2. Create venv
python -m venv venv

# 3. Activate venv (Windows PowerShell)
.\venv\Scripts\activate

# 4. Install numpy first
pip install numpy==1.26.4

# 5. Upgrade tools
pip install --upgrade pip setuptools wheel

# 6. Install spacy
pip install spacy==3.6.1

# 7. Install scispacy
pip install scispacy==0.5.3

# 8. Install medical model
pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.3/en_core_sci_md-0.5.3.tar.gz

# 9. Install remaining dependencies
pip install -r requirements.txt

# 10. Run!
python main.py
```

---

## 🎯 Next Steps

After successful installation:

1. **Try with your own data:**
   ```bash
   python main.py --input data/your_transcript.txt --output results/your_output.json
   ```

2. **Faster processing (skip sentiment):**
   ```bash
   python main.py --no-sentiment
   ```

3. **Explore the Jupyter notebook:**
   ```bash
   jupyter notebook notebooks/demo.ipynb
   ```

4. **Read the full documentation:**
   - [README.md](README.md) - Complete guide
   - [USAGE.md](USAGE.md) - Usage examples
   - [CONTRIBUTING.md](CONTRIBUTING.md) - Developer guide

---

## ✨ System Requirements

- **OS:** Windows 10/11, macOS 10.14+, or Linux
- **Python:** 3.11.9 (tested) or 3.8-3.12
- **RAM:** Minimum 4GB (8GB recommended)
- **Disk:** ~5GB free space
- **Internet:** Required for downloading models

---

## 📞 Need Help?

1. Check the [Troubleshooting section in README.md](README.md#-troubleshooting)
2. Verify all steps were followed in order
3. Make sure virtual environment is activated
4. Check that you're using Python 3.11.9 or compatible version

---

**Last Updated:** 2026-01-05  
**Tested On:** Python 3.11.9, Windows 11  
**Status:** ✅ Verified Working
