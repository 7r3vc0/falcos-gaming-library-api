# 🐺 Falco's Gaming Library API

A Python Flask REST API for managing a personal video game library, featuring automated game cover retrieval through Twitch OAuth authentication and the IGDB API.

## Overview

Falco's Gaming Library is a personal software development project built to explore backend engineering, REST API development, and third-party API integration.

The application allows users to manage a collection of video games, track completion status, organize games by platform, and automatically retrieve game cover artwork.

## Features

- Create, retrieve, update, and delete games.
- Search the library by game title.
- Organize games by platform.
- Track player counts and completion status.
- Automatically retrieve game cover artwork through IGDB.
- Authenticate API requests to IGDB using Twitch OAuth 2.0.
- Interactive API documentation through Swagger.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | REST API framework |
| Requests | HTTP requests and external API integration |
| Twitch OAuth 2.0 | IGDB authentication |
| IGDB API | Game information and cover artwork |
| Flasgger / Swagger | Interactive API documentation |
| HTML, CSS, JavaScript | Frontend interface |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/games` | Retrieve all games |
| GET | `/games?title=<title>` | Search games by title |
| GET | `/games/<id>` | Retrieve a specific game |
| POST | `/games` | Add a new game |
| PUT | `/games/<id>` | Update an existing game |
| DELETE | `/games/<id>` | Delete a game |
| POST | `/games/<id>/boxart` | Retrieve and assign game cover artwork |

### API Documentation

Interactive Swagger documentation is available at:

`/docs/`

## Authentication and External APIs

Falco's Gaming Library integrates with the IGDB API to retrieve video game cover artwork.

Authentication is handled through Twitch OAuth 2.0 using application credentials stored in environment variables.

Required environment variables:

- `TWITCH_CLIENT_ID`
- `TWITCH_CLIENT_SECRET`

Credentials should never be committed to version control.

## Local Development

### Requirements

- Python 3
- pip
- Twitch Developer Application credentials

### Installation

Clone the repository:

```bash
git clone https://github.com/7r3vc0/falcos-gaming-library-api.git
cd falcos-gaming-library-api
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment variables:

```powershell
$env:TWITCH_CLIENT_ID="your_client_id"
$env:TWITCH_CLIENT_SECRET="your_client_secret"
```

Start the application:

```bash
python app.py
```

The application will run locally at:

`http://127.0.0.1:5000`

Swagger documentation:

`http://127.0.0.1:5000/docs/`

## Current Development Status

This project is actively being developed.

Current development priorities include:

- Improving backend organization and maintainability.
- Separating frontend and backend responsibilities.
- Improving error handling.
- Preparing the application for deployment.
- Introducing persistent database storage.

Game data is currently stored in memory and resets when the application restarts.

## Project Purpose

This project is part of my ongoing development as a software engineer, with a focus on Python, backend development, API architecture, and external service integration.