## Minimal telegram app

- Architecture: Webhook based
- Orchestration & serving: `fastapi`
- Telegram interaction : `python-telegram-bot`

### Run with 
`uvicorn main:app --host 0.0.0.0 --port 8080 --reload`