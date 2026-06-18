#!/usr/bin/env python3
"""
Denis Fashion Studio — Portfolio Admin Server
Flask REST API for managing portfolio projects.
"""

import json
import os
import re
import sys
import traceback
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

sys.path.insert(0, r"C:\AI\scripts")
from telegram_notifier import send_telegram_message, format_contact_notification

# ── Configuration ──────────────────────────────────────────────

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
PROJECTS_FILE = DATA_DIR / "projects.json"
PORT = 5050

# Auth password: CLI arg > env var > default
ADMIN_PASSWORD = "admin123"
if len(sys.argv) > 1:
    ADMIN_PASSWORD = sys.argv[1]
elif "ADMIN_PASSWORD" in os.environ:
    ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]

ADMIN_TOKEN = "dfs-admin-token-2026"

# ── Ensure directories exist ───────────────────────────────────

DATA_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)

# ── Flask app ──────────────────────────────────────────────────

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
CORS(app)


# ── Helpers ────────────────────────────────────────────────────

def load_projects():
    """Load projects from JSON file. Returns list."""
    if PROJECTS_FILE.exists():
        with open(PROJECTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_projects(projects):
    """Save projects to JSON file."""
    with open(PROJECTS_FILE, "w", encoding="utf-8") as f:
        json.dump(projects, f, indent=2, ensure_ascii=False)


def check_auth():
    """Verify Bearer token. Returns True if valid."""
    auth = request.headers.get("Authorization", "")
    return auth == f"Bearer {ADMIN_TOKEN}"


def require_auth():
    """Abort with 401 if not authenticated."""
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401
    return None


def slugify(text):
    """Convert text to URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return text[:50]


def sanitize_filename(name):
    """Keep only safe characters in filename."""
    name = name.replace(" ", "_")
    return re.sub(r"[^a-zA-Z0-9._-]", "", name)


# ── Serve static files (index.html, admin.html, uploads) ────────

@app.route("/")
def serve_index():
    return send_from_directory(str(BASE_DIR), "index.html")


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(str(UPLOADS_DIR), filename)


# ── Auth ───────────────────────────────────────────────────────

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    password = data.get("password", "")
    if password == ADMIN_PASSWORD:
        return jsonify({"token": ADMIN_TOKEN})
    return jsonify({"error": "Invalid password"}), 401


# ── Public API ─────────────────────────────────────────────────

@app.route("/api/projects/public", methods=["GET"])
def get_public_projects():
    projects = load_projects()
    visible = [p for p in projects if p.get("visible", True)]
    visible.sort(key=lambda p: p.get("order", 999))
    return jsonify(visible)


# ── Admin API (auth required) ──────────────────────────────────

@app.route("/api/projects", methods=["GET"])
def get_all_projects():
    auth_err = require_auth()
    if auth_err:
        return auth_err
    projects = load_projects()
    projects.sort(key=lambda p: p.get("order", 999))
    return jsonify(projects)


@app.route("/api/projects", methods=["POST"])
def create_project():
    auth_err = require_auth()
    if auth_err:
        return auth_err
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    projects = load_projects()

    # Generate ID from title
    title = data.get("title", "untitled")
    base_id = slugify(title)
    project_id = base_id
    counter = 1
    while any(p.get("id") == project_id for p in projects):
        project_id = f"{base_id}-{counter}"
        counter += 1

    # Create project
    project = {
        "id": project_id,
        "visible": data.get("visible", True),
        "order": len(projects) + 1,
        "title": data.get("title", ""),
        "subtitle": data.get("subtitle", ""),
        "category": data.get("category", ""),
        "niche": data.get("niche", ""),
        "heroImage": data.get("heroImage", ""),
        "heroGradient": data.get("heroGradient", "linear-gradient(135deg, #1a1a2e, #16213e, #0f3460)"),
        "thumbnail": data.get("thumbnail", ""),
        "meta": data.get("meta", {
            "deadline": "",
            "analysis": "",
            "stack": ""
        }),
        "about": data.get("about", ""),
        "competitors": data.get("competitors", {"text": "", "bullets": []}),
        "steps": data.get("steps", []),
        "result": data.get("result", ""),
        "gallery": data.get("gallery", [])
    }

    projects.append(project)
    save_projects(projects)
    return jsonify(project), 201


@app.route("/api/projects/<project_id>", methods=["PUT"])
def update_project(project_id):
    auth_err = require_auth()
    if auth_err:
        return auth_err
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    projects = load_projects()
    for i, p in enumerate(projects):
        if p.get("id") == project_id:
            # Update fields, preserve id and order
            projects[i] = {
                "id": project_id,
                "visible": data.get("visible", p.get("visible", True)),
                "order": data.get("order", p.get("order", i + 1)),
                "title": data.get("title", p.get("title", "")),
                "subtitle": data.get("subtitle", p.get("subtitle", "")),
                "category": data.get("category", p.get("category", "")),
                "niche": data.get("niche", p.get("niche", "")),
                "heroImage": data.get("heroImage", p.get("heroImage", "")),
                "heroGradient": data.get("heroGradient", p.get("heroGradient", "")),
                "thumbnail": data.get("thumbnail", p.get("thumbnail", "")),
                "meta": data.get("meta", p.get("meta", {})),
                "about": data.get("about", p.get("about", "")),
                "competitors": data.get("competitors", p.get("competitors", {})),
                "steps": data.get("steps", p.get("steps", [])),
                "result": data.get("result", p.get("result", "")),
                "gallery": data.get("gallery", p.get("gallery", []))
            }
            save_projects(projects)
            return jsonify(projects[i])

    return jsonify({"error": "Project not found"}), 404


@app.route("/api/projects/<project_id>", methods=["DELETE"])
def delete_project(project_id):
    auth_err = require_auth()
    if auth_err:
        return auth_err
    projects = load_projects()
    filtered = [p for p in projects if p.get("id") != project_id]
    if len(filtered) == len(projects):
        return jsonify({"error": "Project not found"}), 404
    save_projects(filtered)
    return jsonify({"deleted": True})


@app.route("/api/projects/<project_id>/toggle", methods=["PATCH"])
def toggle_project(project_id):
    auth_err = require_auth()
    if auth_err:
        return auth_err
    projects = load_projects()
    for i, p in enumerate(projects):
        if p.get("id") == project_id:
            projects[i]["visible"] = not p.get("visible", True)
            save_projects(projects)
            return jsonify(projects[i])
    return jsonify({"error": "Project not found"}), 404


@app.route("/api/upload", methods=["POST"])
def upload_file():
    auth_err = require_auth()
    if auth_err:
        return auth_err
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    filename = sanitize_filename(file.filename)
    save_path = UPLOADS_DIR / filename

    # Avoid overwrites: append number
    counter = 1
    stem, ext = os.path.splitext(filename)
    while save_path.exists():
        filename = f"{stem}_{counter}{ext}"
        save_path = UPLOADS_DIR / filename
        counter += 1

    file.save(str(save_path))
    url = f"uploads/{filename}"
    return jsonify({"url": url, "filename": filename}), 201


# ── Error handlers ─────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(e):
    traceback.print_exc()
    return jsonify({"error": "Internal server error"}), 500


# ── Contact form (public, no auth) ─────────────────────────────

@app.route("/api/contact", methods=["POST"])
def contact_form():
    """Handle contact form submission and forward to Telegram."""
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    contact = data.get("contact", "").strip()
    message = data.get("message", "").strip()
    consent = data.get("consent", False)
    
    # Validate
    errors = []
    if len(name) < 2:
        errors.append("Имя должно содержать минимум 2 символа")
    if len(contact) < 3:
        errors.append("Укажите ваш Telegram, VK или телефон")
    if len(message) < 10:
        errors.append("Опишите проект подробнее (минимум 10 символов)")
    if not consent:
        errors.append("Необходимо согласие на обработку данных")
    
    if errors:
        return jsonify({"ok": False, "errors": errors}), 400
    
    # Send to Telegram
    text = format_contact_notification(name, contact, message)
    sent = send_telegram_message(text)
    
    return jsonify({
        "ok": True,
        "telegram_sent": sent,
        "message": "Заявка отправлена! Свяжусь с вами в ближайшее время."
    })


# ── Main ───────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  Denis Fashion Studio — Admin Server")
    print(f"  URL:       http://localhost:{PORT}")
    print(f"  Admin:     http://localhost:{PORT}/admin.html")
    print(f"  API:       http://localhost:{PORT}/api/projects/public")
    print(f"  Password:  {ADMIN_PASSWORD}")
    print("=" * 50)
    app.run(host="127.0.0.1", port=PORT, debug=True)
