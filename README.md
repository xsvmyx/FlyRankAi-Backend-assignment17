# FlyRank Assignment 4 + 17 (LLM integration)

## Project Overview

**FlyRank Assignment ** is a RESTful backend web service built with **FastAPI** and **Supabase**. It provides user authentication functionality (user registration and login) and routes with token-based access control (public and protected endpoints).

This project is designed as a modular backend architecture using Python 3.12, Supabase for authentication and database management, Pydantic for data schema validation, and HTTPX for API requests.

---

## Key Features

- **User Authentication**:
  - **Sign Up**: Create a new account with email and password (`POST /auth/signup`).
  - **Login**: Authenticate users and receive access and refresh tokens (`POST /auth/login`).
- **Route Security**:
  - **Public Routes**: Accessible to all users without authentication (`GET /public/info`).
  - **Protected Routes**: Restricted to authenticated users using a valid Supabase Bearer token (`GET /protected/profile`).
- **System Monitoring**:
  - Root endpoint (`GET /`) and health status check (`GET /health`).

---

## Tech Stack

- **Language**: Python 3.12
- **Framework**: FastAPI
- **Authentication & Database**: Supabase (via `supabase-py` SDK and `httpx`)
- **Data Validation**: Pydantic
- **ASGI Server**: Uvicorn
- **Package Management**: UV / Pip

---

## Project Structure

```text
assignment4/
├── src/
│   ├── main.py           # Application entry point and router integration
│   ├── config.py         # Environment variables configuration
│   ├── database.py       # Supabase client setup and connection logger
│   ├── dependencies.py   # User authentication dependency (Bearer token validator)
│   ├── settings.py       # Application logging configuration
│   ├── routers/          # Route handlers
│   │   ├── auth.py       # Registration & login endpoints
│   │   └── infos.py      # Public & protected endpoints
│   └── schemas/          # Data validation schemas
│       └── authSchema.py # Request models for authentication
├── .env                  # Environment variables (Supabase URL, Key, Port)
├── pyproject.toml        # Dependencies and project metadata
└── README.md             # Project documentation
```

---

## Environment Configuration

Create a `.env` file in the root folder of the project with your Supabase credentials:

```env
SUPABASE_URL=https://your-supabase-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
PORT=8000
```

---

## Installation & Setup

1. **Install Dependencies**:
   Using `uv`:
   ```bash
   uv sync
   ```
   Or using standard `pip`:
   ```bash
   pip install -r pyproject.toml
   ```

2. **Run the Server**:
   ```bash
   uvicorn src.main:app --reload --port 8000
   ```

3. **Interactive API Documentation**:
   - **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## API Endpoints Overview

| HTTP Method | Endpoint | Access Level | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Public | Returns welcome message |
| `GET` | `/health` | Public | Checks API health status |
| `POST` | `/auth/signup` | Public | Registers a new user |
| `POST` | `/auth/login` | Public | Logs in user and returns JWT tokens |
| `GET` | `/public/info` | Public | Returns general public information |
| `GET` | `/protected/profile` | Protected | Returns user profile details (requires Bearer token) |





### LLM Provider

This API uses **Groq** with the `llama-3.1-8b-instant` model for support message classification.


### Observation

The model returns the JSON response as a string by default. This needs to be parsed and validated before returning it from the API.