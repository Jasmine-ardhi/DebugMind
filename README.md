# DebugMind

Software failure investigation and repair system for Python projects.

## Run locally

    docker compose up -d

    cd backend
    python3.12 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn main:app --reload

    cd frontend      # second terminal
    npm install && npm run dev

See docs/architecture.md.
