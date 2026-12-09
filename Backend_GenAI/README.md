# Backend GenAI Module

## Overview
This module is responsible for generating AI-powered financial news summaries and market briefings for the News2Market project.

It uses Generative AI with the Llama 3.2 model through Ollama to interpret financial news and existing sentiment analysis results.

## Features
- Generates AI-based financial news summaries.
- Provides company-specific market briefings using stock tickers.
- Explains financial news and sentiment analysis results.
- Integrates the GenAI module with the React frontend through FastAPI.
- Runs the LLM locally using Ollama.

## Technologies Used
- Python
- FastAPI
- Ollama
- Llama 3.2 (1B)
- Pandas
- React (Frontend Integration)

## Files Description

| File | Description |
|---|---|
| `GenAi.py` | Generates financial news briefings using the LLM. |
| `ollama_engine.py` | Handles communication with the local Ollama model. |
| `api.py` | Provides API endpoints to connect the frontend with the GenAI backend. |

## Working Flow
1. The user selects a company ticker from the dashboard.
2. The frontend sends the ticker to the FastAPI backend.
3. The backend retrieves relevant financial news records from the dataset.
4. The Ollama engine sends the news data and prompt to the Llama 3.2 model.
5. The model generates a financial news summary and market briefing.
6. The generated briefing is returned to the frontend and displayed on the dashboard.

## Installation

Install the required Python libraries:

```bash
python -m pip install fastapi uvicorn pandas
```

Install Ollama from https://ollama.com/

Download the Llama model:

```bash
ollama pull llama3.2:1b
```

## Run the Backend

From the main project directory, run:

```bash
python -m uvicorn api:app --reload --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

## Note
This module is developed for academic and research purposes. The generated briefings are for informational purposes only and do not provide investment recommendations.