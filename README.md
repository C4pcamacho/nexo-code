# NEXO CODE 0.3.0

Agente local modular, Android-first, para explorar proyectos, organizar misiones, guardar memoria y realizar auditorías transparentes.

## Instalación rápida en Android (Termux)
1. Descomprime el repositorio.
2. Abre Termux y entra en la carpeta del proyecto.
3. Ejecuta `bash start.sh`.
4. El lanzador instala Python si estás en Termux y falta; Git es opcional. No instala paquetes Python porque el servidor usa solo la biblioteca estándar.
5. Abre `http://127.0.0.1:8765` en el navegador. Mantén Termux abierto.

También puedes ejecutar `python install.py`. En Windows usa `start.bat`.

## Workspace
Por defecto: `./workspace`. Copia ahí el repositorio que quieras analizar. Para usar otra ruta: `NEXO_WORKSPACE=/ruta/a/proyectos python server.py`.

## Qué incluye
- Servidor HTTP local en `127.0.0.1:8765`.
- PWA instalable, explorador y lector de archivos.
- Misiones y memoria persistente SQLite.
- Circuito cognitivo neuronal inspirado en modelos de propagación de señales: percepción, comprensión, memoria, planificación, ingeniería, verificación, protección y aprendizaje por feedback humano.
- API de razonamiento: `POST /api/brain/think` con `{"goal":"..."}`.
- API de feedback: `POST /api/brain/feedback` con `{"goal":"...","helpful":true}`.
- Pesos y feedback guardados en SQLite; tests unitarios en `tests/`.
- Git status/diff en modo solo lectura.
- Cerebro simbólico: análisis estático, revisión de sintaxis Python, marcas TODO/FIXME y sugerencias.
- Instalador/arrancador para Termux y Windows.

## Qué NO hace todavía
- No contiene un LLM ni una red neuronal profunda entrenada. El circuito cognitivo es una simulación ligera inspirada en redes neuronales, con pesos y activación propagada.
- No entrena modelos profundos; solo ajusta pesos del circuito mediante feedback explícito y acotado.
- No reescribe su propio código ni los proyectos automáticamente. El cerebro solo propone planes; no ejecuta acciones.
- No ejecuta comandos arbitrarios ni hace commits.

La siguiente fase puede conectar un modelo GGUF local mediante llama.cpp o un proveedor remoto opcional. En un teléfono con 4 GB de RAM, la inferencia local deberá ser ligera y opcional.

## Seguridad
- El servidor escucha solo en localhost. No lo expongas a Internet.
- El analizador no ejecuta el código que inspecciona.
- El análisis es estático y tiene límites de archivos/tamaño.
- No subas `.env`, claves, keystores, contraseñas ni modelos/pesos sin revisar sus licencias.
- Las mejoras automáticas futuras deben crear rama, copia de seguridad, diff y pruebas; nunca escribir directamente en `main` sin autorización.

## Requisitos
Python 3.10+. Git es opcional. Sin dependencias pip externas.


Consulta `BRAIN-ARCHITECTURE.md` para conocer la inspiración científica, el diseño del circuito y sus límites.
