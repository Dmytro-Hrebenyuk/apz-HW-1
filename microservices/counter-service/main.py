from fastapi import FastAPI

app = FastAPI()
balances = {}


@app.post("/update")
def update(msg: dict):
    user_id = msg["user_Id"]
    amount = msg["amount"]

    if user_id not in balances:
        balances[user_id] = 0

    balances[user_id] += amount

    return {"balance": balances[user_id]}


@app.get("/balance/{user_id}")
def get_balance(user_id: int):
    return {"balance": balances.get(user_id)}

@app.get("/balances")
def get_all_balances():
    return balances




