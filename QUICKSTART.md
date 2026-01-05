# Quick Start Guide

## Daily Startup (After Computer Restart)

Follow these steps in order:

### ☑️ Step 1: Start LM Studio
1. Open the LM Studio application
2. Load your chat model (e.g., llama-3.2-3b-instruct)
3. Load the embedding model: `text-embedding-nomic-embed-text-v1.5`
4. Start the local server (should run on http://localhost:1234)

### ☑️ Step 2: Start Backend Server
Open a terminal and run:
```bash
cd /Users/pvadlamani/email-search-agent
./start-backend.sh
```
Wait for: "Application startup complete"

### ☑️ Step 3: Start Frontend Server
Open a **new terminal** and run:
```bash
cd /Users/pvadlamani/email-search-agent
./start-frontend.sh
```
Wait for: "Local: http://localhost:5173"

### ☑️ Step 4: Open Application
Open your browser and go to:
```
http://localhost:5173
```

---

## Troubleshooting

### Backend won't start
- Make sure LM Studio is running first
- Check that models are loaded in LM Studio
- Verify LM Studio server is on port 1234

### Frontend won't start
- Make sure you're in a different terminal from backend
- Check that backend is running first
- Try: `cd frontend && npm run dev`

### Application loads but queries fail
- Verify both models are loaded in LM Studio
- Check backend terminal for errors
- Restart backend if you just loaded models

---

## Shutdown

To stop the application:

1. **Frontend**: Press `Ctrl+C` in frontend terminal
2. **Backend**: Press `Ctrl+C` in backend terminal
3. **LM Studio**: Can close the application or stop the server

---

## First Time Setup

If this is your first time, see the full [README.md](README.md) for:
- Installation instructions
- Email ingestion
- Configuration options
