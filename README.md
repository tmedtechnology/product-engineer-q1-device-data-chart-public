# Device Data

A minimal starting point for working with device data: a bare Django project
and a small parser library. How you structure the work — and everything you
add on top — is up to you.

## Layout

```
README.md
docker-compose.yml     optional container path for the backend (see below)
backend/
├── config/            Django project, exactly as django-admin startproject made it
├── pap_parser/        pure-Python library that decodes device communication packets
├── manage.py
└── requirements.txt
```

## Prerequisites

- Python 3.12 or newer
- Node.js — the frontend is expected to be built in React; set it up with
  whatever tooling you prefer.

## Backend quick start

```
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ — Django's welcome page confirms the environment
is up and running.

### Prefer a container?

If you would rather not install Python tooling on your host:

```
docker compose up
```

This runs the same Django server inside the official `python` image with the
source mounted; open http://127.0.0.1:8000/ as above. Note that the container
mounts `backend/` only — if you use this path, place the data file (below)
somewhere under `backend/` so the container can see it.

## The data file

You will be given a SQLite file, `device_data.sqlite3`, separately. Place it
wherever suits you (the file name is git-ignored anywhere in the tree) and read it however
you like — no models or helpers are prescribed.

## Reading device packets

Device uploads are stored as framed binary packets. The `pap_parser` package
(under `backend/`) decodes them into physical measurements. For example, to
decode a daily-summary row read from the data file:

```python
from pap_parser import parse_daily_summary

summary = parse_daily_summary(row["data"])   # row["data"] is Base64 text
print(summary.serial_number, summary.use_seconds)
```

See `backend/pap_parser/__init__.py` for the list of entry points, and the
dataclasses in `backend/pap_parser/parser.py` for the fields each one returns.

## Frontend

Build it in React. Tooling, structure, and everything else are your call.

## A note on security

This project asks you to clone and run code on your machine, so it is kept
small enough to read in full — a bare Django project and one pure-stdlib
parser module. You are welcome to review or scan the repository with whatever
tools you like, including AI-assisted review, before you run anything.

- **Pinned dependencies.** Backend dependencies are pinned to exact versions
  in `backend/requirements.txt`.
- **No install-time hooks.** There is nothing here that executes on install —
  the requirements are plain wheels off PyPI.
- **Nothing hidden.** The whole project is plain source in this repository —
  no build blobs, no opaque fetch-and-run steps. Read it end to end.
