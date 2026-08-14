# Customer Support Classification API

## Project Structure

```text
assignment4/
├── evals/
│   ├── cases.json          # Evaluation test cases
│   └── run_eval.py         # Evaluation runner script
├── logs/
│   ├── llm_calls.jsonl     # Structured LLM call logs
│   └── quarantine.jsonl    # Log of failed model outputs
├── prompts/
│   ├── support-v1.md       # Customer support system prompt definition
│   └── support_err.md      # Error repair prompt guidelines
├── src/
│   ├── main.py             # FastAPI entry point & router integration
│   ├── config.py           # Environment variables & LLM configuration
│   ├── database.py         # Supabase client setup
│   ├── dependencies.py     # Bearer token user authentication dependency
│   ├── settings.py         # Application logging configuration
│   ├── llm/
│   │   ├── client.py       # Groq API client initialization
│   │   ├── prompts.py      # Prompt loader utility
│   │   └── schemas.py      # Support request & response Pydantic models
│   ├── routers/
│   │   ├── auth.py         # Authentication endpoints (/auth/signup, /auth/login)
│   │   ├── infos.py        # Information endpoints (/public/info, /protected/profile)
│   │   └── support.py      # Support classification endpoint (/support)
│   └── schemas/
│       └── authSchema.py   # Auth request Pydantic models
├── .env                    # Environment variables (Groq key, Supabase credentials, port)
├── pyproject.toml          # Project dependencies and configuration
├── README.md               # Main project documentation
└── w.md                    # Detailed API & implementation documentation
```

## What the endpoint does

This API classifies customer support messages for a small SaaS company. It receives a customer's message and uses an LLM to determine the most appropriate support category and urgency. The API returns a structured JSON response containing the category, urgency, confidence score, and a short reason explaining the classification. The model output is parsed and validated before being returned. Invalid model responses are repaired once, and persistent failures are rejected with a clear HTTP error instead of returning arbitrary model text.

## Example

Copy and paste:

```bash
curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{"text":"I was charged twice for my subscription this month."}'
```

Example response:

```json
{
  "category": "billing",
  "urgency": "normal",
  "confidence": 0.95,
  "reason": "The customer reports being charged twice for their subscription this month."
}
```


## API Endpoints

### Endpoints Overview

| HTTP Method | Endpoint | Access Level | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Public | Returns welcome message |
| `GET` | `/health` | Public | Health status check |
| `POST` | `/auth/signup` | Public | Register new user via Supabase |
| `POST` | `/auth/login` | Public | User login returning access & refresh tokens |
| `GET` | `/public/info` | Public | Returns public info message |
| `GET` | `/protected/profile` | Protected | Returns authenticated user profile details |
| `POST` | `/support` | Public | Support message classification using LLM |

---

### Root & Health Endpoints

#### GET `/`
Returns welcome message.

- **Access Level:** Public
- **Response (200 OK):**
```json
{
  "message": "Welcome to the FlyRank API"
}
```

#### GET `/health`
Health check status endpoint.

- **Access Level:** Public
- **Response (200 OK):**
```json
{
  "status": "ok"
}
```

---

### Authentication Endpoints

#### POST `/auth/signup`
Creates a new user account via Supabase Auth.

- **Access Level:** Public
- **Request Body:**
```json
{
  "email": "user@example.com",
  "password": "yourpassword"
}
```
- **Response (201 Created):**
```json
{
  "message": "Account Created Successfully",
  "user": {
    "id": "user-uuid",
    "email": "user@example.com",
    "created_at": "2026-08-14T20:00:00Z"
  }
}
```

#### POST `/auth/login`
Authenticates a user and returns Supabase JWT tokens.

- **Access Level:** Public
- **Request Body:**
```json
{
  "email": "user@example.com",
  "password": "yourpassword"
}
```
- **Response (201 Created):**
```json
{
  "message": "Login Successful",
  "access_token": "<jwt_access_token>",
  "refresh_token": "<jwt_refresh_token>",
  "user": {
    "id": "user-uuid",
    "email": "user@example.com"
  }
}
```

---

### Info Endpoints

#### GET `/public/info`
Public route accessible without authentication.

- **Access Level:** Public
- **Response (200 OK):**
```json
{
  "message": "Hello Stranger"
}
```

#### GET `/protected/profile`
Protected route restricted to authenticated users. Requires a valid Supabase Bearer token in the `Authorization` header.

- **Access Level:** Protected (Requires `Authorization: Bearer <access_token>`)
- **Response (200 OK):**
```json
{
  "id": "user-uuid",
  "email": "user@example.com",
  "created_at": "2026-08-14T20:00:00Z"
}
```

---

### Support Classification Endpoint

#### POST `/support`

Receives a customer support message and classifies category & urgency using LLM.

Request:

```json
{
  "text": "I was charged twice for my subscription."
}
```

Successful response:

```json
{
  "category": "billing",
  "urgency": "normal",
  "confidence": 0.95,
  "reason": "The customer reports being charged twice for their subscription."
}
```

### Job Card

The endpoint classifies customer support messages using four categories:

- `billing`
- `bug`
- `feature`
- `other`

Urgency can be:

- `low`
- `normal`
- `high`
- `critical`

The response contains:

- `category`: string
- `urgency`: string
- `confidence`: number between 0 and 1
- `reason`: string

### It must never

- Never invent a category.
- Never invent an urgency level.
- Never add fields.
- Never return anything except the expected JSON object.
- Never guess when the message is unclear.
- Never return raw model output to the API caller.

### When unsure

If the message does not clearly fit a category, use `other` with a confidence below `0.5`. Do not guess.

## Provider and Model

**Provider:** Groq

**Model:** `llama-3.1-8b-instant`

The LLM configuration uses the following environment variables:

```env
GROQ_API_KEY=your_api_key
GROQ_MODEL=llama-3.1-8b-instant
LLM_ENABLED=true
```

`LLM_STUB` is also available for local testing without making model calls.



### Error responses

**422 Unprocessable Entity**

Returned when the model response cannot be parsed or validated after the repair attempt.

Example:

```json
{
  "detail": "Model output failed validation: ..."
}
```

The invalid model output is also stored in:

```text
logs/quarantine.jsonl
```

**504 Gateway Timeout**

Returned when the LLM request exceeds the configured 30-second timeout.

```json
{
  "detail": "LLM request timed out"
}
```

## LLM Reliability Features

### JSON parsing and validation

The model is expected to return JSON. The response is parsed with Python's JSON parser and then validated using the `SupportResponse` Pydantic schema.

A response containing an unknown category or missing fields is considered invalid even if it is valid JSON.

### Repair retry

If the first response cannot be parsed or validated, the API makes exactly one additional LLM call.

The repair request contains:

- the original system prompt
- the original user input
- the rejected model output
- the validation error
- an instruction to return corrected JSON matching the schema

If the second response also fails, the request returns `422`.

### Quarantine logging

Failed model outputs are written to:

```text
logs/quarantine.jsonl
```

Each entry contains:

- the original input
- the validation error
- the prompt version
- the raw rejected model output

Raw model output is never returned to the API caller.

### Timeout

The Groq client uses a **30-second timeout**.

A timeout returns:

```text
504 Gateway Timeout
```

instead of leaving the HTTP request open indefinitely.

### Retry policy

The LLM client retries only transient failures:

- timeout
- `429 Too Many Requests`
- `500 Internal Server Error`
- `502 Bad Gateway`
- `503 Service Unavailable`
- `504 Gateway Timeout`

It does **not** retry:

- `400 Bad Request`
- `401 Unauthorized`
- `403 Forbidden`

The retry delay uses exponential backoff with jitter:

```text
1 second + jitter
2 seconds + jitter
4 seconds + jitter
```

This prevents repeated requests from immediately hitting an already overloaded provider.

### Kill switch

The API can disable the LLM without changing the code or redeploying.

```env
LLM_ENABLED=false
```

When disabled, the endpoint skips the model call and uses the configured deterministic fallback behavior.

### Stub mode

For local development and testing:

```env
LLM_STUB=1
```

The endpoint then returns a deterministic response without calling Groq.

## Logging

Each LLM call records structured information including:

```text
prompt version
model
input tokens
output tokens
duration in milliseconds
whether a repair was required
```

This makes it possible to measure model usage and estimate the cost of running the endpoint at larger volumes.

## Evaluation

**Date:** 2026-08-14  
**Prompt version:** `support-v1`  
**Evaluation set:** 15 manually labelled cases

### Results

**Category:** 10/15 — **66.7%**

**Urgency:** 8/15 — **53.3%**

**Failed cases:** 8/15

The evaluation was intentionally kept small. The goal is to establish a baseline that can be compared against future prompt versions.

### Evaluation failures


#### Case 7

Input:

```text
Can you add an option to export reports as Excel files?
```

The model output could not be parsed after the repair attempt.

Error:

```text
Expecting value: line 1 column 1 (char 0)
```

#### Case 9

Input:

```text
Something is wrong with my payment.
```

Expected:

```json
{
  "category": "other",
  "urgency": "normal"
}
```

Model:

```json
{
  "category": "billing",
  "urgency": "normal"
}
```

The model classified an ambiguous payment-related message as billing.

#### Case 10

Input:

```text
The new update is terrible. Please fix this.
```

Expected:

```json
{
  "category": "other",
  "urgency": "normal"
}
```

Model:

```json
{
  "category": "feature",
  "urgency": "high"
}
```

The model interpreted the complaint as a feature-related request and overestimated the urgency.

#### Case 11

Input:

```text
I need to change the email associated with my account.
```

Expected:

```json
{
  "category": "other",
  "urgency": "normal"
}
```

Model:

```json
{
  "category": "other",
  "urgency": "low"
}
```

The category was correct, but the urgency was too low.

#### Case 12

Input:

```text
My invoice says $200 but I thought my plan was $100.
```

Expected:

```json
{
  "category": "billing",
  "urgency": "normal"
}
```

Model:

```json
{
  "category": "billing",
  "urgency": "high"
}
```

The category was correct, but the urgency was too high.

#### Case 13

Input:

```text
The button does nothing when I click it.
```

Expected:

```json
{
  "category": "bug",
  "urgency": "normal"
}
```

Model:

```json
{
  "category": "other",
  "urgency": "low"
}
```

The model failed to recognize the message as a bug.

#### Case 14

Input:

```text
Can you make the dashboard support multiple languages?
```

The model output could not be parsed after the repair attempt.

Error:

```text
Expecting value: line 1 column 1 (char 0)
```

#### Case 15

Input:

```text
banana purple keyboard spaceship
```

Expected:

```json
{
  "category": "other",
  "urgency": "normal"
}
```

Model:

```json
{
  "category": "other",
  "urgency": "low"
}
```

The category followed the unsure rule, but the urgency was incorrectly classified as low.

## Cost Log

Example structured log for one model call:

```text
prompt_version=support-v1
model=llama-3.1-8b-instant
input_tokens=XX
output_tokens=XX
duration_ms=XX
repair=false
```

For 10,000 requests per day, the estimated usage is:

```text
10,000 × average tokens per request
```

The actual monetary cost depends on the measured token usage and the provider's current pricing.

## What I'd Fix With Another Day

With another day, I would improve the prompt and expand the evaluation set, especially around ambiguous messages and urgency classification, because the current baseline shows that urgency is significantly less reliable than category classification.