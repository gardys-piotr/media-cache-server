# HLS Media Cache Server

A microservice for **caching and serving HLS video content** locally. It reduces load on the upstream video API and provides fast access to videos for local clients.

---

## Features

- **Video Ingestion** – periodically fetches video playlists and segments from the upstream API and stores them locally.  
- **Local Proxy/Cache** – serves `.m3u8` playlists and `.ts`/`.vtt` segments from local cache.  
- **Statistics Reporting** – aggregates download stats every 10 minutes and reports to the upstream API.  
- **Retention Policy** – removes old cached videos that are no longer present in the upstream API.  
- **Clean Architecture** – separation of business logic, API, caching, and persistence.  
- **Asynchronous & Fast** – uses asyncio, `httpx`, and `aiofiles` for efficient I/O.

---

## Requirements

- Python 3.11+  
- Docker & Docker Compose  
- Upstream API credentials (JWT)

---

## Getting Started

### 1. Clone the repository

```bash
git clone git@github.com:gardys-piotr/media-cache-server.git
cd media-cache-server
```
### 2. Configure environment variables

Create a `.env` file with your credentials:

```env
API_USERNAME=your_api_username
API_PASSWORD=your_api_password
CACHE_DIR=/path/to/cache
```

### 3. Build and run with Docker Compose
```bash
docker-compose up --build
```

This will start:
- The Media Cache Service, including:
  - the **FastAPI server** that serves cached videos via
  - the **ingestion loop** that periodically fetches and caches videos from the upstream API
  - the **stats reporting loop** that aggregates and sends download statistics
- A PostgreSQL database


### 4. Access the API

Get cached video playlist:

`GET http://localhost:8000/api/v1/videos/{video_id}`

## Project Structure
```
app/
├── api/                 # FastAPI endpoints
├── business_logic/      # Core ingestion & HLS handling
├── core/                # Settings, scheduler, Local file caching
├── db/                  # Database session & init
├── models/              # SQLAlchemy models
├── schemas/             # Pydantic schemas
├── services/            # Statistics aggregation & reporting
├── auth.py              # Token management
├── deps.py              # DB depends
├── main.py              # Run app 
```