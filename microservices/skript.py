import asyncio
import httpx
import time

FACADE_URL = "http://localhost:8080"
NUM_CLIENTS = 10
NUM_TRANSACTIONS = 10000

async def do_transaction(client_id, session, user_id, amount=1):
    payload = {"user_Id": user_id, "amount": amount}
    resp = await session.post(f"{FACADE_URL}/transaction", json=payload)
    data = resp.json()
    return data["balance"], data.get("logging_ms", 0), data.get("counter_ms", 0)

async def client_worker(client_id, user_id, amount=1):
    logging_total = 0
    counter_total = 0
    async with httpx.AsyncClient() as session:
        for _ in range(NUM_TRANSACTIONS):
            balance, log_ms, counter_ms = await do_transaction(client_id, session, user_id, amount)
            logging_total += log_ms
            counter_total += counter_ms
    return logging_total, counter_total

async def run_test_scenario(user_ids):
    start_time = time.time()
    tasks = []
    for i in range(NUM_CLIENTS):
        user_id = user_ids[i % len(user_ids)]
        tasks.append(asyncio.create_task(client_worker(i, user_id)))
    results = await asyncio.gather(*tasks)
    total_time = time.time() - start_time

    total_logging = sum(r[0] for r in results)
    total_counter = sum(r[1] for r in results)
    total_requests = NUM_CLIENTS * NUM_TRANSACTIONS

    print(f"Total requests: {total_requests}")
    print(f"Total time: {total_time:.2f} sec")
    print(f"Requests per second: {total_requests/total_time:.2f}")
    print(f"Total logging-service time (ms): {total_logging:.0f}")
    print(f"Total counter-service time (ms): {total_counter:.0f}\n")
    async with httpx.AsyncClient() as session:
        for user_id in user_ids:
            resp = await session.get(f"{FACADE_URL}/user/{user_id}")
            data = resp.json()
            print(f"User {user_id} final balance: {data['balance']} | Total transactions: {len(data['transactions'])}")

if __name__ == "__main__":
    #asyncio.run(run_test_scenario(user_ids=list(range(1, 11))))
    asyncio.run(run_test_scenario(user_ids=[1]*NUM_CLIENTS))