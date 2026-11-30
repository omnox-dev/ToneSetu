<div align="center">

# 🎙️ ToneSetu

### Voice-First Indian Social Protocol Transformer

**Speak raw in Hinglish, Hindi, Marathi, or English. Send diplomatically calibrated messages in any context.**

[![Python](https://img.shields.io/badge/Python-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Groq](https://img.shields.io/badge/Groq-Whisper%20%2B%20120B-F55036?style=for-the-badge)](https://groq.com)
[![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](./docker-compose.yml)
[![Vercel](https://img.shields.io/badge/Vercel-Serverless%20Ready-000000?style=for-the-badge&logo=vercel&logoColor=white)](./vercel.json)

[Overview](#-the-problem--solution) •
[Live Scenarios](#-interactive-context-simulator) •
[Architecture](#-architecture) •
[Quick Start](#-quick-start) •
[API Reference](#-api-reference)

</div>

---

## 🎯 The Problem & Solution

In India, typing polite, relationship-safe messages across high-context social hierarchies—**RWA/Society elders, Landlords, Engineering Managers, HR, Campus TPOs, and Domestic Staff**—is slow and stressful, especially when frustrated or speaking faster in **Hinglish, Hindi, or Marathi**.

**ToneSetu** turns raw spoken vents into culturally calibrated, send-ready messages in one voice-first flow:

| Context | Raw Spoken Vent | ToneSetu Calibrated Output |
| :--- | :--- | :--- |
| **RWA / Elders** (`Izzat / Soft`) | *"Arre Sharma ji ko bolo tanker 3 ghante se late hai, shaam tak solve karo."* | *"Respected Sharma ji, the water tanker has been delayed by 3 hours. Kindly help coordinate an update by this evening."* |
| **Landlord** (`Firm / Escalate`) | *"4 din se geyser kharab hai, aaj 7 PM tak nahi aaya toh Urban Company bula lunga."* | *"Hi Ramesh ji, the geyser has been out of order for 4 days. If the electrician cannot visit by 7:00 PM today, I will arrange a repair and share the receipt."* |
| **Corporate Slack** (`Izzat / Soft`) | *"Vikram sir ko bolo bug mil gaya hai, 3:55 pe staging pe aa jayega, demo smooth hoga."* | *"Hi Vikram, we identified the connection pool issue and are deploying the hotfix to staging now—it will be live by 3:55 PM ahead of the 4:00 PM HDFC demo."* |
| **Domestic Staff** (`Warm / Local`) | *"Sunita didi 10 baje aa jao pooja ke baad, nasta aur sabzi bana dena."* | *"Sunita didi, no problem at all—please come at 10 AM after the pooja and prepare breakfast and lunch together."* |

---

## 📱 Interactive Context Simulator

The prototype includes a responsive, mobile-friendly **WhatsApp Web & Slack Desktop Simulator** with live multi-message thread context:

- **WhatsApp — Society & Home:** *Sharma Ji (RWA Secretary)*, *Ramesh (Flat Owner)*, *Sunita Didi (Cook)*
- **Slack — Acme Corp HQ:** *@vikram.malhotra (VP Eng)*, *#client-hdfc-escalations*, *@hr-ops*
- **Campus — Placement Chaos:** *Prof. Kulkarni (TPO Head)*, *Ananya (TechCorp HR)*, *2026 Placement Chaos Grp*, *Deshmukh Sir (CC Lab)*
- **Live Controls:** Switch **Tone Register** (`Izzat / Soft`, `Firm / Escalate`, `Warm / Local`) and **Output Script** (`Formal English`, `Natural Hinglish`, `Devanagari हिंदी`) on the fly.
- **Mobile-First:** Full-screen `← Chats` navigation, **Tap or Hold** microphone capture, and zero horizontal overflow.

---

## 🏗 Architecture

```mermaid
flowchart LR
    A["🎙️ Browser Mic\n(Tap or Hold)"] --> B["POST /api/transcribe\nGroq Whisper v3 Turbo"]
    B --> C["🧠 Context + Thread History\n(WhatsApp / Slack / Campus)"]
    C --> D["POST /api/transform\nGroq openai/gpt-oss-120b"]
    D --> E["💬 Calibrated Message\nInjected into Chat Composer"]
```

- **Zero-Key Startup + BYOK:** Boots cleanly with **no `.env` file**. Visitors can paste their own `GROQ_API_KEY` directly in the UI (sent per-request via `X-Groq-Api-Key` and stored only in browser `localStorage`).

---

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended — One Command)
```bash
docker compose up --build
```
Open **`http://localhost:3000`** in your browser.
*(No `.env` file required! Optionally pass `GROQ_API_KEY=gsk_...` in your shell or paste it in the UI.)*

### Option 2: Local Python (Without Docker)
```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 3000
```
Open **`http://localhost:3000`**.

### Option 3: Vercel Deployment
1. Push this folder to GitHub.
2. Import into Vercel — [vercel.json](./vercel.json) automatically serves `index.html` at `/` and routes `/api/*` to [api/index.py](./api/index.py).

---

## 📡 API Reference

<details>
<summary><b>Click to expand endpoints &amp; project structure</b></summary>

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the interactive single-page simulator (`index.html`) |
| `GET` | `/api/health` | Returns server status, active STT/LLM models, and key status |
| `POST` | `/api/transcribe` | Transcribes audio via `whisper-large-v3-turbo` (supports `X-Groq-Api-Key`) |
| `POST` | `/api/transform` | Calibrates transcript with thread context via `openai/gpt-oss-120b` |

```text
prototype/
├── api/
│   └── index.py           # Vercel Python serverless entrypoint
├── app.py                 # FastAPI backend (STT + Protocol Engine)
├── index.html             # Responsive WhatsApp / Slack / Campus simulator UI
├── docker-compose.yml     # One-command container setup (port 3000)
├── Dockerfile             # python:3.13-slim production image
├── requirements.txt       # Minimal FastAPI + Groq dependencies
├── vercel.json            # Vercel static + serverless routing
└── .env.example           # Environment variable template
```

</details>
