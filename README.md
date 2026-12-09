# Portable Local AI Tutor (Zero-Install USB 3.2 Edition)

A complete, cross-platform (**Windows, Linux, macOS**) local AI tutor designed to run directly from an **exFAT-formatted USB 3.2 flash drive / portable SSD** with **zero installation** and **zero leftover footprint** on the host PC.

## USB Directory Tree

```text
USB_ROOT/
├── start_windows.bat          # Windows launcher (prepares Python environment + opens browser)
├── start_linux_mac.sh         # Zero-install Linux/macOS launcher (handles exFAT noexec check + browser)
├── setup_usb.py               # One-time provisioning helper to stage binaries, Python & GGUFs onto USB
├── README.md
├── bin/                       # Cross-platform portable binaries (no host install)
│   ├── README.md
│   ├── win-x64/               # Vulkan llama-server.exe (+ CPU fallback + DLLs) & portable Python
│   ├── linux-x64/             # llama-server (+ .so) & standalone Python
│   ├── macos-arm64/           # llama-server (Metal) & standalone Python
│   └── macos-x64/             # llama-server (Intel) & standalone Python
├── models/                    # Quantized GGUF models (loaded with --mmap for fast USB 3.2 sequential reads)
│   ├── models_manifest.json
│   ├── Qwen3-1.7B-Q4_K_M.gguf         # Low-spec tier (<= 8 GB RAM, CPU-only)
│   ├── Phi-4-mini-instruct-Q4_K_M.gguf # Low-spec STEM tier
│   ├── Qwen3-8B-Q4_K_M.gguf           # Mid-spec tier (16 GB RAM or entry GPU)
│   ├── Gemma-3-12B-it-Q4_K_M.gguf     # High-spec tier (>= 24 GB RAM or >= 8 GB VRAM)
│   ├── Qwen3-14B-Q4_K_M.gguf          # High-spec tier
│   └── embeddings/                    # Offline embedding models (nomic-embed-text GGUF / fastembed ONNX)
├── backend/                   # FastAPI + Hardware Router + Hybrid RAG Engine
│   ├── config.py
│   ├── hardware_router.py
│   ├── rag_engine.py
│   ├── main.py
│   └── requirements.txt
├── frontend/                  # Self-contained offline single-page Web UI (no external CDNs)
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── study_materials/           # Starter notes are seeded when fewer than five files exist
├── vector_store/              # Persistent FAISS / ChromaDB + NumPy + BM25 index + manifest.json
├── data/                      # Strictly USB-contained runtime state (zero host writes)
│   ├── chats/                 # Saved study sessions (JSON)
│   ├── cache/                 # Redirected PYCACHE, HF_HOME, XDG_CACHE_HOME
│   ├── tmp/                   # Redirected TEMP / TMP / TMPDIR
│   └── logs/                  # backend.log, llama_server.log
└── tests/
    └── test_tutor.py
```

## First-Time Setup

On an internet-connected machine, run `python setup_usb.py` to stage the latest
llama.cpp binaries for supported platforms and download the Qwen3 1.7B and 8B
starter models. This downloads several large archives and model files. Add
`--fetch-win-python` to also stage Windows Python and backend dependencies.
On the target computer, launch `start_windows.bat` or
`sh start_linux_mac.sh`; the launcher uses a bundled Python when available,
otherwise creates a project-local virtual environment. The backend listens only
on `http://127.0.0.1:8420`.

## Key Engineering Highlights

1. **USB-Contained Runtime State**: `start_windows.bat`, `start_linux_mac.sh`, and `backend/config.py` (`enforce_usb_isolation()`) redirect temp files, Python caches, Hugging Face caches, and the FastEmbed model cache onto the USB drive.
2. **USB 3.2 exFAT I/O Optimization**: `hardware_router.py` launches `llama-server` with `--mmap --no-mlock`, avoiding unnecessary host RAM duplication while leveraging sequential USB 3.2 read speeds and OS page cache.
3. **Dynamic Hardware Routing**: Inspects free/total RAM, physical/logical CPU cores, AVX2/AVX-512/NEON flags, NVIDIA VRAM (`nvidia-smi`), Apple Silicon Metal unified memory, and Vulkan/DRM GPUs to pick a model tier and `-t` / `-ngl` / `-c` flags automatically. The UI lists available GGUFs and supports clean model switching; GPU startup failures retry in CPU mode.
4. **Zero-Hallucination Study Mode**: Extracts PDFs page-by-page (`PyMuPDF` primary, `pypdf` fallback), tracks `(source, chapter, page)` metadata, combines dense embeddings + `BM25Okapi` via Reciprocal Rank Fusion (RRF), enforces `temperature=0.1`, and refuses to guess when evidence is absent from `/study_materials`.

5. 
