# Local LLM Guide (Ollama)

_Last updated: 2026-12-06_

**My machine:** 12-core Intel (Alder Lake), 16 GB RAM, Intel UHD iGPU (no NVIDIA, so it runs on CPU only).
**Rule of thumb:** models up to ~4B parameters are comfortable, 7–8B work but are slow, 11B+ are too heavy.

## Which model for which job

| Task | Use | Why |
|---|---|---|
| Everyday chat, summaries, emails | `llama3.2:3b` | Well-rounded, fast, natural tone |
| Coding help, structured output (JSON) | `qwen2.5:3b` | Strongest small model for code and following formats |
| Maths, logic, step-by-step reasoning | `phi4-mini` | Trained heavily on reasoning data |
| Best overall quality, or **images** | `gemma3:4b` | Largest of the set, multilingual, understands images |
| Reading screenshots and documents _(later)_ | `qwen2.5vl:3b` | Vision model that is good at text in images |
| Very fast, basic image captions _(later)_ | `moondream` | Tiny (1.7 GB) |

## What decides the choice

1. **Size (parameters: 1B / 3B / 7B ...).** Bigger usually means smarter but slower and more RAM. Approximate RAM needed is ~0.6 GB per 1B parameters at the default 4-bit setting, plus overhead.
2. **What it was trained for.** Coding (Qwen), reasoning (Phi), chat (Llama) or general use (Gemma). A small model trained for your task can beat a bigger general one.
3. **Modality.** Text only, or text and images (vision).
4. **Context window.** How much text it can read at once. All of these handle 32K–128K tokens, but long inputs are slow on CPU.
5. **Quantization (q4 / q8 / fp16).** Compression level. The default q4 is the best trade-off; q8 is slightly better but needs twice the RAM.
6. **License.** Llama, Gemma and Qwen each have their own terms; Phi is MIT. They are all fine for personal use.
7. **Speed on my hardware.** On CPU, expect roughly 8–15 tokens/sec for 3–4B models.

## How to do it yourself (step by step)

### 1. Check your hardware first
```bash
free -h        # RAM: total and available. "available" is what models can use
nproc          # CPU cores
lspci | grep -iE 'vga|3d|nvidia'   # which GPU. NVIDIA = fast, Intel = CPU only
df -h ~        # free disk space (each model takes 1–8 GB)
```
**Why:** this decides which model sizes you can run.

### 2. Install Ollama
```bash
curl -fsSL https://ollama.com/install.sh | sh
```
- `curl` downloads the install script and `| sh` runs it.
- It asks for sudo because it copies the `ollama` binary into `/usr/local/bin` and creates a background **service**.
- Check that it worked:
```bash
ollama --version
systemctl status ollama        # is the service running? (press q to quit)
curl localhost:11434           # should reply "Ollama is running"
```
**How it works:** Ollama runs as a server on port 11434. The `ollama` command, and any app you build, talk to that server.

### 3. Find models
- Browse **https://ollama.com/library**. Each model page lists its sizes as tags, e.g. `llama3.2:1b`, `llama3.2:3b`.
- A name is written `name:tag`. The tag is usually the size; with no tag you get the default.

### 4. Download (pull) a model
```bash
ollama pull qwen2.5:3b
```
Models are saved in `/usr/share/ollama/.ollama/models` (when installed as a service).

### 5. Run and chat
```bash
ollama run qwen2.5:3b                     # interactive chat
ollama run qwen2.5:3b "Explain Docker in 3 lines"   # one-shot answer
ollama run gemma3:4b "Describe this ./pic.png"      # image (vision models only)
```
Inside a chat: `/bye` exits, `/?` shows help, `/show info` shows model details, `/set verbose` prints speed (tokens/sec).

### 6. Manage models
```bash
ollama list      # what's downloaded
ollama ps        # what's loaded in RAM right now
ollama stop <m>  # unload from RAM
ollama rm <m>    # delete from disk
```

### 7. Use it from code (API)
```bash
curl localhost:11434/api/generate -d '{"model":"qwen2.5:3b","prompt":"hi","stream":false}'
```
Python, JS and other code talk to the same API (`pip install ollama`).

## Quick commands

```bash
ollama list                 # installed models
ollama run qwen2.5:3b       # chat (type /bye to exit)
ollama ps                   # what's loaded in memory
ollama rm <model>           # delete to free disk
```

## Log (my own notes)

Tested with `ollama run <model> --verbose "<prompt>"`. "eval rate" = output speed (reading speed is ~5–8 tok/s, so 12+ feels live).

| Date | Model | Task tried | Speed | Verdict |
|---|---|---|---|---|
| 2026-12-07 | llama3.2:3b | Explain REST API in 2 sentences | 14.9 tok/s | Accurate, concise, followed the length limit |
| 2026-12-07 | qwen2.5:3b | Python palindrome function, "code only" | 15.8 tok/s | Fastest. Ignored "code only" (added an explanation). **Bug:** its example claims "A man, a plan, a canal: Panama" returns True, but the code doesn't strip punctuation, so it returns False. Always test code from small models. |
| 2026-12-07 | phi4-mini | Speed = 180 km / 2.5 h, show steps | 12.6 tok/s | Correct (72 km/h), clear steps |
| 2026-12-07 | gemma3:4b | Why is the sky blue, 2 sentences | 12.4 tok/s | Correct, best-written answer; slowest (largest) |
