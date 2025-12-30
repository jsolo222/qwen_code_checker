# Installation Guide

## Quick Install (3 Steps)

### 1. Install Ollama

**Windows:**
- Download from https://ollama.ai/download
- Run installer
- Ollama will start automatically

**Linux/Mac:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Install Qwen Model

```bash
ollama pull qwen2.5:0.5b
```

This downloads the model (~500MB). Takes a few minutes.

### 3. Start Ollama (if not running)

```bash
ollama serve
```

Keep this running in a terminal.

## Verify Installation

### Check Ollama is running:
```bash
# Should return model list
ollama list
```

### Check Qwen is installed:
```bash
# Should show qwen2.5:0.5b in list
ollama list | grep qwen
```

### Test the checker:
```bash
python test_checker.py
```

## That's It!

No Python packages to install - uses only standard library!

The checker is ready to use.

---

## Troubleshooting

### "Connection refused" error
- Start Ollama: `ollama serve`
- Check it's running: `curl http://localhost:11434/api/tags`

### "Model not found"
- Pull model: `ollama pull qwen2.5:0.5b`
- Verify: `ollama list`

### Slow reviews
- First run is slower (model loading)
- Subsequent reviews are faster (~50-200ms)
- Use GPU for faster performance (optional)

## Optional: GPU Acceleration

For faster reviews, install GPU support:

```bash
# CUDA (NVIDIA)
# Follow Ollama GPU installation guide

# Or use CPU (works fine, just slower)
# No additional setup needed
```

---

**Installation Complete!** ✅

