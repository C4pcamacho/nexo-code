import json
import os
import sqlite3
import subprocess
import mimetypes
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = Path(__file__).resolve().parent
WEB = BASE / "web"
WORKSPACE = Path(os.environ.get("NEXO_WORKSPACE", str(BASE / "workspace"))).expanduser().resolve()
DB = BASE / "data" / "nexo.sqlite3"
HOST = "127.0.0.1"
PORT = int(os.environ.get("NEXO_PORT", "8765"))
MAX_FILE = 300_000
IGNORE_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".next", "dist", "build"}
IGNORE_FILES = {".env", ".env.local", "id_rsa", "id_ed25519"}
TEXT_EXTS = {
    ".txt", ".md", ".html", ".htm", ".css", ".js", ".mjs", ".cjs", ".ts", ".tsx",
    ".jsx", ".json", ".py", ".java", ".kt", ".c", ".h", ".cpp", ".hpp", ".rs",
    ".go", ".php", ".xml", ".yml", ".yaml", ".toml", ".ini", ".sql", ".sh",
    ".bat", ".ps1", ".gitignore", ".webmanifest"
}

WORKSPACE.mkdir(parents=True, exist_ok=True)
DB.parent.mkdir(parents=True, exist_ok=True)

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        category TEXT NOT NULL DEFAULT 'project',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS neural_weights (
        edge TEXT PRIMARY KEY, weight REAL NOT NULL
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS brain_feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT, goal TEXT NOT NULL, helpful INTEGER NOT NULL,
        note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    con.commit()
    return con

def safe_path(rel):
    rel = (rel or "").replace("\\", "/")
    candidate = (WORKSPACE / rel).resolve()
    if candidate != WORKSPACE and WORKSPACE not in candidate.parents:
        raise ValueError("Ruta fuera del espacio de trabajo")
    return candidate

def is_ignored(path):
    name = path.name.lower()
    sensitive = (name in IGNORE_FILES or name.startswith(".env") or
                 path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".keystore", ".jks"})
    return any(part in IGNORE_DIRS for part in path.parts) or sensitive

def scan_tree():
    items = []
    count = 0
    for current, dirs, names in os.walk(WORKSPACE):
        cur = Path(current)
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS and not (cur / d).is_symlink())
        for name in sorted(names):
            p = cur / name
            if is_ignored(p) or p.is_symlink():
                continue
            rel = p.relative_to(WORKSPACE).as_posix()
            try:
                size = p.stat().st_size
            except OSError:
                continue
            items.append({"path": rel, "size": size, "ext": p.suffix.lower()})
            count += 1
            if count >= 3000:
                return items
    return items

def run_git(args):
    try:
        p = subprocess.run(
            ["git", "-C", str(WORKSPACE), *args],
            capture_output=True, text=True, timeout=8,
            encoding="utf-8", errors="replace"
        )
        return {"available": True, "returncode": p.returncode,
                "stdout": p.stdout[:50000], "stderr": p.stderr[:5000]}
    except FileNotFoundError:
        return {"available": False, "error": "Git no está instalado"}
    except subprocess.TimeoutExpired:
        return {"available": False, "error": "Git superó el tiempo límite"}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def log_message(self, fmt, *args):
        print("[NEXO]", fmt % args)

    def send_json(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def body_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000:
            raise ValueError("Solicitud demasiado grande")
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/health":
                return self.send_json({"ok": True, "name": "NEXO CODE", "version": "0.3.1",
                                       "workspace": str(WORKSPACE), "brain": "neuro-inspired-circuit-v1"})
            if path == "/api/brain/analyze":
                from cognition import analyze_workspace
                return self.send_json(analyze_workspace(BASE, WORKSPACE))
            if path == "/api/brain/memories":
                with db() as con:
                    rows = [dict(r) for r in con.execute("SELECT * FROM memories ORDER BY id DESC LIMIT 100")]
                return self.send_json({"memories": rows})
            if path == "/api/brain/circuit":
                from neural_core import NODES, BASE_EDGES
                with db() as con:
                    weights = {r["edge"]: r["weight"] for r in con.execute("SELECT edge, weight FROM neural_weights")}
                return self.send_json({"nodes": NODES, "edges": [{"from": a, "to": b, "weight": weights.get(a+"->"+b, w)} for (a,b),w in BASE_EDGES.items()]})
            if path == "/api/brain/feedback":
                with db() as con:
                    rows = [dict(r) for r in con.execute("SELECT * FROM brain_feedback ORDER BY id DESC LIMIT 50")]
                return self.send_json({"feedback": rows})
            if path == "/api/selfcheck":
                from cognition import analyze_workspace
                return self.send_json(analyze_workspace(BASE, BASE))
            if path == "/api/tree":
                return self.send_json({"files": scan_tree(), "workspace": str(WORKSPACE)})
            if path == "/api/file":
                rel = parse_qs(parsed.query).get("path", [""])[0]
                target = safe_path(rel)
                if not target.is_file() or is_ignored(target):
                    return self.send_json({"error": "Archivo no permitido o inexistente"}, 404)
                if target.stat().st_size > MAX_FILE:
                    return self.send_json({"error": "Archivo demasiado grande para esta versión"}, 413)
                try:
                    content = target.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    return self.send_json({"error": "El archivo no parece ser texto UTF-8"}, 415)
                return self.send_json({"path": rel, "content": content})
            if path == "/api/tasks":
                with db() as con:
                    rows = [dict(r) for r in con.execute("SELECT * FROM tasks ORDER BY id DESC")]
                return self.send_json({"tasks": rows})
            if path == "/api/git/status":
                return self.send_json(run_git(["status", "--short", "--branch"]))
            if path == "/api/git/diff":
                return self.send_json(run_git(["diff", "--", "."]))
            return super().do_GET()
        except ValueError as e:
            return self.send_json({"error": str(e)}, 400)
        except Exception as e:
            return self.send_json({"error": "Error interno: " + str(e)}, 500)

    def do_POST(self):
        try:
            data = self.body_json()
            if self.path == "/api/tasks":
                title = str(data.get("title", "")).strip()[:160]
                description = str(data.get("description", "")).strip()[:4000]
                if not title:
                    return self.send_json({"error": "La tarea necesita un título"}, 400)
                with db() as con:
                    cur = con.execute("INSERT INTO tasks(title, description) VALUES (?, ?)",
                                      (title, description))
                    task_id = cur.lastrowid
                return self.send_json({"ok": True, "id": task_id}, 201)
            if self.path == "/api/brain/think":
                from neural_core import think
                with db() as con:
                    memories = [dict(r) for r in con.execute("SELECT id, content, category FROM memories ORDER BY id DESC LIMIT 100")]
                    weights = {r["edge"]: r["weight"] for r in con.execute("SELECT edge, weight FROM neural_weights")}
                goal = str(data.get("goal", "")).strip()[:2000]
                if not goal:
                    return self.send_json({"error": "Escribe un objetivo"}, 400)
                return self.send_json(think(goal, memories, weights))
            if self.path == "/api/brain/feedback":
                from neural_core import adjust_weights
                goal = str(data.get("goal", "")).strip()[:2000]
                helpful = data.get("helpful") is True
                note = str(data.get("note", "")).strip()[:1000]
                if not goal:
                    return self.send_json({"error": "Falta el objetivo evaluado"}, 400)
                with db() as con:
                    weights = {r["edge"]: r["weight"] for r in con.execute("SELECT edge, weight FROM neural_weights")}
                    updated = adjust_weights(weights, helpful)
                    for edge, weight in updated.items():
                        con.execute("INSERT INTO neural_weights(edge, weight) VALUES(?, ?) ON CONFLICT(edge) DO UPDATE SET weight=excluded.weight", (edge, weight))
                    con.execute("INSERT INTO brain_feedback(goal, helpful, note) VALUES (?, ?, ?)", (goal, int(helpful), note))
                return self.send_json({"ok": True, "learned": True, "method": "bounded-human-feedback", "automatic_code_changes": False})
            if self.path == "/api/brain/memories":
                content = str(data.get("content", "")).strip()[:3000]
                category = str(data.get("category", "project")).strip()[:40] or "project"
                if not content:
                    return self.send_json({"error": "La memoria está vacía"}, 400)
                with db() as con:
                    cur = con.execute("INSERT INTO memories(content, category) VALUES (?, ?)", (content, category))
                return self.send_json({"ok": True, "id": cur.lastrowid}, 201)
            if self.path == "/api/tasks/status":
                task_id = int(data.get("id", 0))
                status = str(data.get("status", ""))
                if status not in {"pending", "doing", "done"}:
                    return self.send_json({"error": "Estado no válido"}, 400)
                with db() as con:
                    con.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
                return self.send_json({"ok": True})
            return self.send_json({"error": "Ruta no encontrada"}, 404)
        except (ValueError, json.JSONDecodeError) as e:
            return self.send_json({"error": str(e)}, 400)
        except Exception as e:
            return self.send_json({"error": "Error interno: " + str(e)}, 500)

if __name__ == "__main__":
    print("NEXO CODE 0.3.1")
    print("Workspace:", WORKSPACE)
    print(f"Abre http://{HOST}:{PORT}")
    try:
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except OSError as exc:
        if getattr(exc, "errno", None) == 98:
            print(f"\nEl puerto {PORT} ya está ocupado.")
            print("Detén la instancia anterior de NEXO CODE (Ctrl+C en su Termux) y vuelve a iniciar.")
        else:
            raise
