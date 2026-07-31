# Honeypot

A web-based honeypot application — a deliberately exposed, fake-vulnerable app designed to attract, log, and study malicious activity.

## What's inside

- **`Code/app/`** — the honeypot application backend
- **`Code/honeypot.db`** — SQLite database storing captured activity
- **`Code/seed.py`** — script to seed the database with initial/demo data
- **`Code/static/`** — static assets served by the app (including avatar images, suggesting a fake login/user system used as bait)
- **`Configuration-files-backup/`** — backup of configuration used for deployment/setup
- **`Documentations/`** — write-ups on the project

## Why it's here

Honeypots are a core defensive-security technique: instead of trying to block attackers outright, you give them something that looks real to interact with, then log everything they do. This project builds one from scratch — backend, fake user data, and logging — as a hands-on way to learn attacker behavior and detection.

## Structure

```
Code/
  app/
  static/
    avatars/
  honeypot.db
  seed.py
  requirements.txt
  .env
Configuration-files-backup/
Documentations/
```

## Notes

`.env` and `honeypot.db` are included in the repo as-is (likely for demo/coursework purposes) — if reusing this, swap in your own environment variables and start from a fresh database rather than the committed one.
