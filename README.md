# AI Research Tool

AI Research Tool is an AI research assistant with a FastAPI API. Send it a research question and an email address, and it searches the web with Tavily, uses Google's Gemini 2.0 Flash model through a LangChain agent to write a structured HTML report with references, turns the report into a formal email, and sends it with SendGrid.

## Features

- Web search with Tavily across reliable and academic sources
- Structured HTML research report (introduction, trends, sector-wise analysis, challenges, future outlook, references)
- Report converted into a formal email with a subject line
- Email delivery with SendGrid
- FastAPI endpoint: POST /send-summary/ with a query and a recipient email
- Script mode in main.py for a one-off research email

## Tech stack

- Python 3.12, managed with uv
- FastAPI and Uvicorn
- LangChain with Google Gemini 2.0 Flash (langchain-google-genai)
- Tavily for web search
- SendGrid for email
- python-dotenv for API keys

## Setup

```bash
git clone https://github.com/ikramhashmi/ai-research-tool.git
cd ai-research-tool
uv sync
```

Create a `.env` file in the project folder with your API keys and sender address:

```
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
SENDGRID_API_KEY=your_sendgrid_api_key
FROM_EMAIL=your_sender_email
```

## Run

Start the API:

```bash
uv run uvicorn api:app --reload
```

Then send a research request:

```bash
curl -X POST http://localhost:8000/send-summary/ -H "Content-Type: application/json" -d '{"query": "your research question", "to_email": "recipient@example.com"}'
```

Or run the script directly:

```bash
uv run python main.py
```
