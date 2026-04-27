# Stripe Payment Intent MVP

用 FastAPI + Stripe.js 實作完整金流流程的學習專案，涵蓋 Payment Intent 建立、前端付款表單、Webhook 簽章驗證。

## 架構

```
stripe/
├── backend/
│   ├── main.py          # FastAPI server
│   ├── pyproject.toml   # 依賴管理（uv）
│   └── .env.example     # 環境變數範本
└── frontend/
    └── index.html       # Stripe.js 付款表單
```

## 付款流程

```
前端                          後端                        Stripe
 |                              |                            |
 |── POST /create-payment-intent ──►                         |
 |◄── { clientSecret } ─────────|                            |
 |                              |                            |
 |── stripe.confirmPayment() ───────────────────────────────►|
 |                              |                            |
 |◄── redirect to /success ─────────────────────────────────|
 |                              |                            |
 |                              |◄── POST /webhook ──────────|
 |                              |    payment_intent.succeeded|
```

## 環境設定

**1. 複製環境變數範本**

```bash
cp backend/.env.example backend/.env
```

填入 `.env`：

```
STRIPE_SECRET_KEY=sk_test_...       # Stripe Dashboard → API Keys
STRIPE_WEBHOOK_SECRET=whsec_...     # 執行 stripe listen 後取得
```

**2. 安裝依賴**

```bash
cd backend
uv sync
```

**3. 在前端填入 Publishable Key**

編輯 `frontend/index.html`，將 `pk_test_...` 換成你的 publishable key：

```javascript
const stripe = Stripe('pk_test_...');
```

## 啟動

**Terminal 1 — 後端 server**

```bash
cd backend
uv run uvicorn main:app --reload --port 8000
```

**Terminal 2 — 本地 Webhook（需安裝 Stripe CLI）**

```bash
stripe listen --forward-to localhost:8000/webhook
```

執行後將印出的 `whsec_...` 填入 `.env` 的 `STRIPE_WEBHOOK_SECRET`，再重啟 server。

## 測試付款

用瀏覽器開啟 `frontend/index.html`，輸入以下測試卡號：

| 情境 | 卡號 |
|------|------|
| 付款成功 | `4242 4242 4242 4242` |
| 卡片被拒 | `4000 0000 0000 0002` |
| 餘額不足 | `4000 0000 0000 9995` |
| 需要 3DS 驗證 | `4000 0025 0000 3155` |

到期日填任意未來日期，CVC 填任意 3 位數。

付款成功後：
- 瀏覽器 redirect 到 `/success` 顯示付款結果
- Terminal 1 印出 `Payment succeeded: pi_xxx, amount: 1000`
- Terminal 2 顯示 Stripe 送出的 webhook 事件

## API Endpoints

| Method | Path | 說明 |
|--------|------|------|
| POST | `/create-payment-intent` | 建立 PaymentIntent，回傳 clientSecret |
| POST | `/webhook` | 接收 Stripe 事件，驗證簽章並處理付款結果 |
| GET | `/success` | 付款完成後的 redirect 頁面 |

## 為什麼需要 Webhook？

`/success` redirect 依賴使用者的瀏覽器，若用戶付款後關閉視窗或網路中斷，server 不會收到通知。Webhook 由 Stripe 主動發送，不依賴前端，是確認付款的唯一可靠來源。業務邏輯（更新訂單、寄確認信）應在 `/webhook` 處理，而非 `/success`。
