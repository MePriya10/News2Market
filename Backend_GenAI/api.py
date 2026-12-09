
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from GenAi import (
    load_prediction_data,
    select_company_records,
    save_briefing
)

from ollama_engine import (
    check_ollama,
    generate_market_explanation
)


# Create FastAPI application
app = FastAPI(
    title="News2Market GenAI API",
    description="API for AI-generated financial news briefings",
    version="1.0"
)


# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Request format
class BriefingRequest(BaseModel):
    ticker: str = Field(min_length=1, max_length=15)


# Home route
@app.get("/")
def home():
    return {
        "message": "News2Market GenAI API is running"
    }


# Check backend and Ollama
@app.get("/api/health")
def health_check():
    try:
        check_ollama()

        return {
            "status": "success",
            "message": "GenAI and Ollama are working"
        }

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )


# Get available companies
@app.get("/api/companies")
def get_companies():
    try:
        df = load_prediction_data()

        companies = sorted(
            df["ticker"]
            .dropna()
            .astype(str)
            .str.upper()
            .unique()
            .tolist()
        )

        return {
            "status": "success",
            "companies": companies
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Generate AI market briefing
@app.post("/api/briefing")
def generate_briefing(request: BriefingRequest):

    ticker = request.ticker.strip().upper()

    try:
        # Load existing ML predictions
        df = load_prediction_data()

        # Select company news
        records = select_company_records(
            df,
            ticker
        )

        # Check local LLM
        check_ollama()

        # Generate GenAI explanation
        explanation = generate_market_explanation(
            ticker,
            records
        )

        # Save generated briefing
        saved_file = save_briefing(
            ticker,
            records,
            explanation
        )

        return {
            "status": "success",
            "ticker": ticker,
            "records_count": len(records),
            "briefing": explanation,
            "saved_file": str(saved_file)
        }

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )
