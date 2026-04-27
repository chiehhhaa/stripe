import os

import stripe
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/create-payment-intent")
async def create_payment_intent():
    intent = stripe.PaymentIntent.create(
        amount=1000,
        currency="usd",
        automatic_payment_methods={"enabled": True},
    )
    return JSONResponse({"clientSecret": intent.client_secret})


@app.post("/webhook")
async def webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, WEBHOOK_SECRET)
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    if event["type"] == "payment_intent.succeeded":
        intent = event["data"]["object"]
        print(f"Payment succeeded: {intent['id']}, amount: {intent['amount']}")

    return JSONResponse({"status": "ok"})


@app.get("/success")
async def success(payment_intent: str = None):
    intent = stripe.PaymentIntent.retrieve(payment_intent)
    return HTMLResponse(f"""
    <h2>付款成功</h2>
    <p>Payment Intent ID：{intent.id}</p>
    <p>金額：{intent.amount / 100} {intent.currency.upper()}</p>
    <p>狀態：{intent.status}</p>
    """)
