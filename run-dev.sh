#!/bin/bash

echo "Starting local LLM dashboard..."

# Run backend
cd backend && source .venv/bin/activate && uvicorn src.main:app --reload --port 5051 &

# Run frontend
cd frontend && npm run dev -- --port 5050
