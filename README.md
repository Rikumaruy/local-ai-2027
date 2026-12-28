<p align="center">
  <img src="docs/cover.png" width="440" alt="The Complete Guide to Running AI Locally in 2027. From your first model to an offline workflow.">
</p>

# The Complete Guide to Running AI Locally in 2027

**From your first model to an offline workflow.**

Can a small language model read a meeting note and tell you who actually agreed to do something? Start with a laptop, one model and twelve short notes.

```bash
git clone https://github.com/metamorphicc/local-ai-2027.git
cd local-ai-2027
python owl.py inspect
python owl.py size 8 4
python owl.py replay
```

The first three checks run with Python 3.11+ and no extra packages. The replay uses handwritten examples and synthetic timings. A live run requires [Ollama](https://ollama.com/download) and downloaded weights.

```bash
ollama pull qwen2.5:0.5b
python owl.py bench qwen2.5:0.5b
```
