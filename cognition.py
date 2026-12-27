"""NEXO CODE symbolic cognition: transparent checks, not a trained neural network."""
from pathlib import Path
import ast

SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "data"}
TEXT = {".py", ".js", ".mjs", ".ts", ".html", ".css", ".md", ".json", ".yml", ".yaml", ".toml", ".sql", ".sh"}
MAX_FILES = 1200
MAX_BYTES = 500_000

def collect(root):
    result=[]
    root=Path(root).resolve()
    for p in root.rglob("*"):
        try:
            relative_parts = p.relative_to(root).parts
        except ValueError:
            continue
        if any(part in SKIP for part in relative_parts):
            continue
        if p.is_file() and p.suffix.lower() in TEXT and not p.is_symlink():
            try:
                if p.stat().st_size <= MAX_BYTES:
                    result.append(p)
            except OSError:
                pass
        if len(result) >= MAX_FILES:
            break
    return result

def analyze_workspace(app_root, target_root):
    app_root=Path(app_root).resolve(); target_root=Path(target_root).resolve()
    files=collect(target_root)
    findings=[]; python_ok=0; python_bad=[]; todo=0; total_bytes=0
    for path in files:
        try:
            raw=path.read_bytes(); total_bytes += len(raw)
            content=raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        todo += content.count("TODO") + content.count("FIXME")
        if path.suffix.lower()==".py":
            try:
                ast.parse(content, filename=str(path)); python_ok += 1
            except SyntaxError as exc:
                python_bad.append({"file": str(path.relative_to(target_root)), "line": exc.lineno, "message": exc.msg})
    if not files:
        findings.append({"level":"info", "title":"Workspace vacío", "detail":"Añade o selecciona un proyecto para analizarlo."})
    if python_bad:
        findings.append({"level":"warning", "title":"Errores de sintaxis Python", "detail":f"Se encontraron {len(python_bad)} archivo(s) con errores. Revisa las ubicaciones indicadas.", "items":python_bad[:20]})
    else:
        findings.append({"level":"success", "title":"Sintaxis Python", "detail":f"{python_ok} archivo(s) Python analizados; no se detectaron errores de sintaxis."})
    if todo:
        findings.append({"level":"info", "title":"Pendientes detectados", "detail":f"Hay {todo} marcas TODO/FIXME que conviene revisar."})
    findings.append({"level":"info", "title":"Alcance del análisis", "detail":f"{len(files)} archivos de texto inspeccionados ({total_bytes/1024:.1f} KB). No se ejecutó código del proyecto."})
    suggestions=[
        "Priorizar los errores de sintaxis y añadir pruebas automatizadas.",
        "Revisar funciones grandes y separar responsabilidades en módulos pequeños.",
        "Antes de modificar archivos, crear una rama Git y guardar un diff revisable.",
        "Mantener secretos y archivos de configuración privados fuera del repositorio."
    ]
    return {"ok":True,"mode":"symbolic-audit-v1","files":len(files),"python_valid":python_ok,"python_errors":python_bad,"todo_count":todo,"findings":findings,"suggestions":suggestions,"automatic_changes":False}
