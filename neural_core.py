"""NEXO's lightweight neural-inspired cognitive circuit. Not a biological brain or trained LLM.

Uses small specialist units, weighted signal propagation, persistent associations,
and feedback-based weight adjustment. Designed for low-resource devices.
"""
from collections import defaultdict
import re

NODES = {
    "input": {"label": "Percepción", "role": "normaliza la solicitud"},
    "understand": {"label": "Comprensión", "role": "identifica intención y entidades"},
    "memory": {"label": "Memoria", "role": "recupera experiencias relevantes"},
    "planning": {"label": "Planificación", "role": "divide el objetivo en pasos"},
    "coding": {"label": "Ingeniería", "role": "propone trabajo sobre código"},
    "verification": {"label": "Verificación", "role": "comprueba riesgos y resultados"},
    "safety": {"label": "Protección", "role": "bloquea acciones peligrosas"},
    "learning": {"label": "Aprendizaje", "role": "ajusta asociaciones con feedback"},
}
BASE_EDGES = {
    ("input", "understand"): 0.90, ("understand", "memory"): 0.65,
    ("understand", "planning"): 0.90, ("memory", "planning"): 0.55,
    ("planning", "coding"): 0.85, ("coding", "verification"): 0.90,
    ("planning", "safety"): 0.80, ("coding", "safety"): 0.75,
    ("verification", "learning"): 0.70, ("learning", "memory"): 0.50,
    ("safety", "verification"): 0.60,
}
KEYWORDS = {
    "coding": {"codigo", "código", "archivo", "funcion", "función", "bug", "error", "programa", "python", "javascript", "js", "html", "css", "git", "repositorio", "implementar", "refactorizar"},
    "verification": {"prueba", "test", "comprobar", "verificar", "validar", "error", "fallo", "seguro"},
    "memory": {"recuerda", "recordar", "antes", "memoria", "aprendimos", "experiencia"},
    "planning": {"plan", "pasos", "crear", "construir", "mejorar", "arreglar", "analizar", "revisar"},
    "safety": {"borrar", "eliminar", "main", "publicar", "secreto", "clave", "contraseña", "password", "desplegar"},
}
STOP = {"para", "como", "cómo", "que", "qué", "con", "una", "uno", "los", "las", "del", "por", "sobre", "desde", "este", "esta", "quiero", "puedes", "hacer", "the", "and", "for", "with"}

def tokens(text):
    return [x for x in re.findall(r"[a-záéíóúñ0-9_]+", str(text).lower()) if len(x) > 2 and x not in STOP]

def think(goal, memories=None, weights=None, rounds=3):
    """Run a small deterministic activation circuit and return an explainable plan."""
    memories = memories or []
    weights = weights or {}
    words = set(tokens(goal))
    activity = defaultdict(float)
    activity["input"] = 1.0
    activity["understand"] = 0.35
    for node, keys in KEYWORDS.items():
        hits = len(words.intersection(keys))
        if hits:
            activity[node] += min(1.0, 0.25 + hits * 0.22)
    memory_hits = []
    for item in memories[:100]:
        body = str(item.get("content", ""))
        overlap = words.intersection(tokens(body))
        if overlap:
            score = len(overlap) / max(1, len(words))
            if score >= 0.12:
                memory_hits.append({"id": item.get("id"), "content": body[:500], "score": round(score, 3)})
    memory_hits.sort(key=lambda x: x["score"], reverse=True)
    if memory_hits:
        activity["memory"] += min(1.0, 0.3 + memory_hits[0]["score"])
    edges=[]
    for (src, dst), base in BASE_EDGES.items():
        w = float(weights.get(src + "->" + dst, base))
        edges.append((src, dst, max(0.05, min(1.5, w))))
    for _ in range(max(1, min(5, int(rounds)))):
        next_activity = defaultdict(float)
        for src, dst, weight in edges:
            next_activity[dst] += activity[src] * weight * 0.55
        for node, value in next_activity.items():
            activity[node] = max(activity[node], min(2.0, value))
    ranked = sorted(((k, round(v, 3)) for k, v in activity.items()), key=lambda x: x[1], reverse=True)
    sensitive = bool(activity["safety"] >= 0.45 or any(x in words for x in {"borrar", "eliminar", "secreto", "contraseña", "password"}))
    plan = ["Identificar el objetivo y los archivos relevantes.", "Preparar una propuesta pequeña y reversible.", "Ejecutar comprobaciones y revisar el diff."]
    if "coding" not in activity or activity["coding"] < 0.35:
        plan[1] = "Aclarar el contexto y reunir la información necesaria antes de actuar."
    if sensitive:
        plan.insert(0, "DETENER acciones destructivas o sensibles y solicitar autorización explícita.")
    return {"engine": "nexo-circuit-v1", "description": "Circuito neuronal inspirado en propagación de señales; no es una red biológica ni un LLM.", "goal": str(goal)[:2000], "activity": [{"id": k, "label": NODES[k]["label"], "activation": v, "role": NODES[k]["role"]} for k,v in ranked if k in NODES], "memory_matches": memory_hits[:5], "plan": plan, "requires_approval": sensitive, "can_execute": False}

def adjust_weights(weights, feedback, rate=0.025):
    """Small bounded reinforcement from explicit human feedback only."""
    positive = bool(feedback)
    result = dict(weights)
    for edge, base in BASE_EDGES.items():
        key = edge[0] + "->" + edge[1]
        current = float(result.get(key, base))
        delta = rate if positive else -rate
        result[key] = round(max(0.05, min(1.5, current + delta)), 4)
    return result
