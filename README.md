## Demo : https://youtu.be/0z099LOco-c
## Customer Feedback : https://youtu.be/1-_Bza9AS-c

# Portable Local AI Tutor

An offline-first enterprise and field-operations workspace that runs a local language model and answers questions from your own manuals, policies, SOPs, and notes. The project combines a small browser UI, a FastAPI backend, llama.cpp inference, and hybrid document retrieval.

The goal is to make a prepared copy of the project easy to carry and use on Windows, Linux, and macOS, with runtime data and model caches directed to the project drive. It is not a guarantee of zero writes to the host: the operating system, Python, browser, GPU drivers, or security software may still keep their own temporary data.

## What it does

- Runs chat inference locally through `llama-server`; the backend binds to `127.0.0.1` and defaults to port `8420`.
- Reads PDF, Markdown, and plain-text study materials, retaining source filename and page metadata for retrieved passages.
- Uses local FastEmbed embeddings (`BAAI/bge-small-en-v1.5`) when its ONNX model is cached, with a BM25 lexical index and reciprocal-rank fusion. If FastEmbed weights are not present, the backend can use an optional llama.cpp embedding GGUF or a deterministic feature-hashing fallback.
- Offers a strict study mode that supplies retrieved excerpts to the model, requests inline page citations, and refuses questions when the evidence gate finds no relevant material.
- Profiles host memory, CPU, and available GPU information, recommends a model from `/models`, and supports switching models in the UI.
- Saves the document index, cache, logs, and chats under the project directory.
- Generates five original starter Markdown resources if `/study_materials` contains fewer than five supported files.

Strict study mode is designed to reduce unsupported answers, not to mathematically guarantee that a language model will never hallucinate. Check important answers against the cited source. The evidence gate is retrieval-based; good results depend on the quality and text extractability of the supplied documents.

## Requirements

### Provisioning computer

- Python 3.10 or newer (the setup script uses the standard library for downloads; optional packages may be used when installed).
- Internet access to download llama.cpp release archives and GGUF models.
- Several gigabytes of free storage. The default 1.7B and 8B GGUF models require substantial space; the 8B model is several gigabytes.

### Computer running the tutor

- Windows x64, Linux x64/ARM64, or macOS x64/ARM64, subject to availability of a compatible llama.cpp binary and Python wheels for the platform.
- Python 3.10+ and internet access on first launch if dependencies are not already installed or bundled. A prepared offline copy must include a compatible Python runtime, installed dependencies, model files, and inference binaries.
- Enough available RAM for the selected model. The router makes a best-effort estimate; actual requirements vary with context size, operating system, and GPU.

The launchers prefer a compatible Python runtime bundled in the project when available. Otherwise, they create a project-local `.venv` and install `backend/requirements.txt`, which requires internet access. This fallback is convenient for development but is not a zero-install/offline first run.

## Quick start on Windows

Open PowerShell in the project directory. Provisioning is a one-time step on an internet-connected computer:

```powershell
py -3 setup_usb.py
```

By default, setup stages llama.cpp binaries for the supported platform folders and downloads the starter models listed in `models/models_manifest.json`. Downloads can be large. To also prepare the Windows embeddable Python runtime and install backend dependencies into it:

```powershell
py -3 setup_usb.py --fetch-win-python
```

Then start the application:

```powershell
.\start_windows.bat
```

Open <http://127.0.0.1:8420> if the launcher does not open a browser automatically. Keep the launcher window open while using the tutor; press `Ctrl+C` there to stop the backend cleanly.

For development without the launcher, create and populate a virtual environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python backend\main.py
```

## Linux and macOS

Run setup on an internet-connected machine:

```sh
python3 setup_usb.py
```

Start the app from the project root:

```sh
sh start_linux_mac.sh
```

The launcher creates `.venv` and installs dependencies if no usable runtime is present. It opens the browser when the health endpoint responds. On Linux, a USB filesystem mounted with `noexec` can prevent bundled binaries from running; use a filesystem/mount configuration that permits execution, or run the project from a suitable local directory.

## Provisioning options

```text
python setup_usb.py [--tier {none,starter,low,mid,high,all}]
                    [--fetch-llama [PLATFORM ...]]
                    [--fetch-win-python]
                    [--fetch-embed]
```

- The default tier is `starter`: Qwen3 1.7B and Qwen3 8B as configured in the model manifest.
- The default `--fetch-llama` selection is `all`. To select targets explicitly, for example:

  ```sh
  python setup_usb.py --fetch-llama win-x64 linux-x64 macos-arm64 macos-x64
  ```

- `--tier none` skips chat-model downloads; `--tier low`, `mid`, `high`, or `all` selects manifest tiers.
- `--fetch-win-python` stages the Windows embeddable Python runtime and installs `backend/requirements.txt` into it. This option is Windows x64-specific.
- `--fetch-embed` downloads the optional llama.cpp embedding GGUF. FastEmbed is the default document embedder when its ONNX model is available locally.

Setup uses the latest llama.cpp GitHub release and Hugging Face model repositories named in `models/models_manifest.json`. Release asset names can change; if a platform asset is unavailable, provisioning reports the error and that platform may need to be staged separately.

The setup script does not currently download the FastEmbed ONNX weights, and backend initialization is local-files-only. For offline use, provide the `BAAI/bge-small-en-v1.5` ONNX model files in `models/embeddings/` using FastEmbed's model download workflow before launch. Alternatively, provision the optional embedding GGUF with `--fetch-embed`. If neither embedding model is available, the app still indexes documents with its feature-hashing fallback, which is less semantically capable.

## Using the tutor

1. Start the application with the appropriate launcher.
2. Add PDFs, `.md`, or `.txt` files using the sidebar upload/drop area, or copy them into `study_materials/` and select **Sync**.
3. Keep **Strict Compliance Mode** enabled for source-grounded operational and compliance questions.
4. Review the retrieved excerpts and page citations shown below each response.
5. Use the **Model** dropdown to switch among GGUF models in `models/`. The inference process restarts when a model is changed.

The backend attempts to use GPU offload when supported and falls back to CPU mode if GPU startup fails. Inference speed and which models fit depend on the target machine and the exact binary build/drivers. A GGUF model is not included in the source checkout by default; it must be downloaded or supplied locally.

Scanned/image-only PDFs may not contain extractable text and are not OCR-processed by this project. For best retrieval, provide text-based PDFs or OCR them before adding them to the library.

## Project layout

```text
portable-ai-tutor/
├── README.md
├── setup_usb.py                 # Downloads llama.cpp, models, and optional Windows Python
├── start_windows.bat            # Windows launcher
├── start_win.bat                # Legacy Windows launcher
├── start_linux_mac.sh           # Linux/macOS launcher
├── bin/                         # Platform inference binaries and optional runtimes
├── models/
│   ├── models_manifest.json     # Model names, repositories, and hardware notes
│   └── embeddings/              # FastEmbed cache and optional embedding GGUF
├── backend/
│   ├── main.py                  # FastAPI app, lifecycle, chat and document APIs
│   ├── config.py                # Paths, ports, model profiles, runtime isolation
│   ├── hardware_router.py       # Hardware profiler and llama-server management
│   ├── rag_engine.py            # Parsing, embeddings, BM25, FAISS, prompts
│   ├── seed_resources.py        # Original starter study notes
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── study_materials/             # User documents and generated starter notes
├── vector_store/                # Generated FAISS index, vectors, chunks, manifest
├── data/
│   ├── chats/                   # Saved local study sessions
│   ├── cache/                   # Runtime caches and temporary files
│   └── logs/                    # Backend and inference logs
└── tests/
    └── test_tutor.py
```

`bin/`, GGUF weights, the vector index, chats, logs, and personal study documents are runtime or user data, not required source files. Keep large weights and private documents out of public Git history.

## HTTP endpoints

The local API includes:

| Endpoint | Purpose |
| --- | --- |
| `GET /api/health` | Backend, inference, and indexing status |
| `GET /api/hardware` | Hardware and inference diagnostics |
| `GET /api/models` | Discoverable models and current recommendation |
| `POST /api/models/switch` | Stop and start inference with a selected model |
| `GET /api/documents` | List indexed and available study files |
| `POST /api/documents/upload` | Upload and index a supported document |
| `POST /api/documents/reindex` | Rescan the study folder |
| `DELETE /api/documents/{filename}` | Remove a study document |
| `POST /api/chat` | Stream a chat response and retrieved evidence |
| `GET /api/chats` | List saved study sessions |

The server binds to loopback by default and has no authentication. Do not expose it to a public network without adding appropriate access controls.

## Runtime storage and privacy

The launchers and backend redirect common Python, Hugging Face, FastEmbed, and temporary-file locations into project folders. This keeps the application’s intended caches and data alongside the project, but does not control all host operating-system behavior. The browser stores its own history/cache according to browser settings.

Chats and uploaded documents may contain sensitive information. Treat `data/chats/`, `study_materials/`, logs, and backups accordingly. The `.gitignore` excludes common generated/runtime paths, but review `git status` before every commit.

## Git push checklist

Study materials and private documents are excluded from Git by the repository's `.gitignore`. Before pushing source changes:

```powershell
git status --short
git add README.md .gitignore backend/main.py backend/rag_engine.py models/models_manifest.json frontend/app.js frontend/index.html frontend/styles.css tests/test_tutor.py
git diff --cached --stat
git diff --cached --name-only
git commit -m "Update portable AI workspace"
git push origin main
```

The example `git add` command stages only source/configuration files; do not stage `study_materials/`, `vector_store/`, `data/`, `bin/`, model weights, or environment folders. Add paths explicitly instead of using `git add .`, especially when working with private study documents.

## Tests

From the project root with backend dependencies installed:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On Linux/macOS, substitute `.venv/bin/python`. Tests cover hardware/model selection, binary fallback command construction, local embedding configuration, RAG relevance/refusal behavior, starter-resource generation, and USB-directed environment paths.

## Troubleshooting

- **No model or inference binary:** check `models/` and `bin/<platform>/`; rerun provisioning on an internet-connected machine.
- **Model download is incomplete:** check free disk space and network access, remove only the incomplete model file, then run setup again.
- **GPU startup fails:** inspect `data/logs/llama_server.log`. The manager retries in CPU mode where a usable binary is available; CPU inference may be slower.
- **Port 8420 is in use:** stop the other local service before launching this app.
- **Documents appear but retrieval is empty:** use **Sync**, confirm the PDF contains extractable text, and ask a question that matches the contents.
- **Linux says permission denied:** check the USB mount options for `noexec`; exFAT itself does not preserve normal Unix executable permissions.

## Project vision

Portable Local AI Tutor aims to make private, locally run study assistance practical on everyday computers: bring the application, models, and learning materials together; adapt inference to the computer available; and make textbook evidence visible so students can verify answers. The priority is portability and offline use after provisioning, transparent citations, and a simple study workflow—not a claim that every model will run quickly on every computer or that AI output is infallible.
