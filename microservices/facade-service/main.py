from fastapi import FastAPI
import httpx
import time

app = FastAPI()

LOGGING_URL = "http://logging-service:8081"
COUNTER_URL = "http://counter-service:8082"

last_logging_call_ms = 0
last_counter_call_ms = 0

@app.post("/transaction")
async def transaction(msg: dict):
    global last_logging_call_ms, last_counter_call_ms

    user_id = msg["user_Id"]
    amount = msg["amount"]

    transaction_id = int(time.time() * 1000)
    payload = {
        "transaction_ID": transaction_id,
        "user_Id": user_id,
        "amount": amount,
    }

    async with httpx.AsyncClient() as client:
        start = time.time()
        await client.post(f"{LOGGING_URL}/log", json=payload)
        last_logging_call_ms = (time.time() - start) * 1000

        start = time.time()
        resp = await client.post(f"{COUNTER_URL}/update", json=payload)
        last_counter_call_ms = (time.time() - start) * 1000

    balance = resp.json()["balance"]

    return {
        "transaction_ID": transaction_id,
        "balance": balance,
        "logging_ms": last_logging_call_ms,
        "counter_ms": last_counter_call_ms
    }

@app.get("/timing")
def get_timing():
    return {
        "last_logging_call_ms": last_logging_call_ms,
        "last_counter_call_ms": last_counter_call_ms
    }

@app.post("/reset-timing")
def reset_timing():
    global last_logging_call_ms, last_counter_call_ms
    last_logging_call_ms = 0
    last_counter_call_ms = 0
    return {"status": "reset"}