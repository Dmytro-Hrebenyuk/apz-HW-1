from fastapi import FastAPI

app = FastAPI()
transactions = {}

@app.post("/log")
def log_transaction(msg: dict):
    transactions[msg["transaction_ID"]] = msg
    print("LOG:", msg)
    return {"status": "ok"}

@app.get("/user/{user_id}")
def get_transactions(user_id: int):
    user_transactions = [t for t in transactions.values() if t["user_Id"] == user_id]
    return {"transactions": user_transactions}