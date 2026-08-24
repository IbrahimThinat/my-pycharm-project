from fastapi import FastAPI
from pydantic import BaseModel
from agent_loop import ask_insight_bot

app = FastAPI(title="Insight Bot API")

class AskRequest(BaseModel):
    question: str

class AskResponse(BaseModel):
    answer: str

@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    answer = ask_insight_bot(request.question)
    return AskResponse(answer=answer)

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=3979)
