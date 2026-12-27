<div align="center">
  <img src="docs/nexo-banner.svg" alt="NEXO CODE — Local Intelligence" width="100%">
  <br>
  <p><strong>Tu espacio local para pensar, explorar y construir software.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/version-0.3.1-f04452?style=flat-square" alt="Version 0.3.1">
    <img src="https://img.shields.io/badge/platform-Android%20%7C%20Termux-55d69b?style=flat-square" alt="Android and Termux">
    <img src="https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square" alt="Python 3.10+">
    <img src="https://img.shields.io/badge/dependencies-zero-858b99?style=flat-square" alt="No external dependencies">
    <img src="https://img.shields.io/badge/license-MIT-e9b65c?style=flat-square" alt="MIT License">
  </p>
  <p><em>LOCAL FIRST · EXPLAINABLE · MODULAR · BUILT TO GROW</em></p>
</div>

---

## ✳ Bienvenido a NEXO

NEXO CODE es un prototipo local y modular pensado primero para Android. Reúne una interfaz conversacional, un circuito cognitivo experimental, memoria persistente y herramientas para inspeccionar proyectos.

La idea es construir el sistema por etapas: primero una base local transparente y segura; después, módulos opcionales más capaces.

> **Estado honesto del proyecto:** NEXO todavía no contiene un LLM ni una red neuronal profunda entrenada. Su motor actual es un circuito ligero inspirado en la propagación de señales. Procesa objetivos, activa módulos, busca recuerdos relacionados y propone pasos; no genera conocimiento abierto ni ejecuta acciones por su cuenta.

## ◈ La experiencia

- **Conversación:** envía solicitudes al circuito cognitivo y observa su respuesta estructurada.
- **Cerebro:** visualiza percepción, comprensión, memoria, planificación, ingeniería, verificación, protección y aprendizaje.
- **Memoria:** guarda decisiones y contexto en una base SQLite local.
- **Workspace:** explora y lee archivos de texto de tus proyectos.
- **Misiones:** organiza objetivos y actualiza su progreso.
- **Git:** consulta el estado y el diff en modo de solo lectura.
- **Auditoría:** inspecciona archivos de texto y sintaxis Python sin ejecutar el proyecto.

## 🚀 Inicio rápido en Android

### 1. Preparar Termux

Necesitas Python 3.10 o superior. Git es opcional.

```bash
pkg update
pkg install python git
```

### 2. Entrar en la carpeta

Descomprime el proyecto y abre Termux en su ubicación. Por ejemplo:

```bash
cd ~/storage/downloads/nexo-code
```

Ajusta la ruta si guardaste la carpeta en otro lugar.

### Antes de reemplazar una instalación anterior

Si ya usabas NEXO, conserva tus datos locales antes de sustituir la carpeta:
- `data/` contiene la base SQLite con recuerdos y misiones.
- `workspace/` contiene los proyectos que copiaste para inspeccionarlos.

Copia esas dos carpetas a un lugar seguro y vuelve a colocarlas dentro de la nueva carpeta `nexo-code` después de extraerla. Esta entrega no incluye bases de datos ni proyectos personales.

### 3. Iniciar NEXO

```bash
python install.py
```

También puedes usar:

```bash
bash start.sh
```

### 4. Abrir la interfaz

En el navegador de tu teléfono entra en:

**http://127.0.0.1:8765**

Mantén Termux abierto mientras utilizas NEXO. Si el navegador ofrece instalar la aplicación, puedes añadirla a la pantalla de inicio.

### Si aparece «puerto ocupado»

Solo puede haber una instancia escuchando en el mismo puerto. Vuelve a Termux, detén el servidor anterior con `Ctrl+C` y ejecuta de nuevo `python install.py`.

## 🧠 Cómo funciona el circuito

El motor de `neural_core.py` utiliza unidades especializadas y pesos ajustables con feedback humano explícito.

| Módulo | Función |
|---|---|
| Percepción | Recibe y normaliza la solicitud |
| Comprensión | Identifica intención y términos |
| Memoria | Busca recuerdos relacionados |
| Planificación | Propone una secuencia de pasos |
| Ingeniería | Detecta solicitudes relacionadas con código |
| Verificación | Refuerza la comprobación de resultados |
| Protección | Marca solicitudes sensibles |
| Aprendizaje | Ajusta asociaciones con feedback acotado |

El endpoint conversacional de esta versión es `POST /api/brain/think` y recibe:

```json
{"goal":"Analizar el proyecto y proponer mejoras"}
```

La respuesta incluye actividad del circuito, coincidencias de memoria, un plan y señales de autorización. **No ejecuta el plan.**

## 🧰 Arquitectura del proyecto

```text
nexo-code/
├── cognition.py              # Auditoría estática del workspace
├── neural_core.py            # Circuito cognitivo experimental
├── server.py                 # Servidor HTTP y API local
├── install.py                # Preparación e inicio
├── start.sh                  # Lanzador para Termux
├── start.bat                 # Lanzador para Windows
├── data/                     # Base SQLite creada al iniciar
├── workspace/                # Proyectos que quieras inspeccionar
├── tests/
│   └── test_neural_core.py   # Pruebas del circuito
├── docs/
│   └── nexo-banner.svg       # Identidad visual del README
└── web/
    ├── index.html            # Interfaz PWA
    ├── style.css             # Sistema visual
    ├── app.js                # Interacción y API
    ├── manifest.webmanifest  # Instalación PWA
    └── sw.js                 # Caché y actualización
```

## 🔒 Seguridad y límites

- El servidor escucha en `127.0.0.1`; no lo expongas directamente a Internet.
- El explorador restringe las rutas al directorio `workspace`.
- La auditoría inspecciona texto; no ejecuta el código analizado.
- Git se consulta en modo de solo lectura.
- NEXO no ejecuta comandos arbitrarios, no hace commits y no modifica proyectos automáticamente.
- Las acciones sensibles requieren revisión y autorización explícita.
- No guardes contraseñas, tokens, claves privadas ni archivos `.env` en el workspace.

## 🧪 Pruebas

Desde la carpeta raíz:

```bash
python -m unittest discover -s tests -v
```

## 🛣️ Próximas etapas

1. Mejorar el circuito y sus pruebas con datos controlados.
2. Añadir herramientas de contexto y recuperación de memoria.
3. Diseñar una capa de acciones revisables con permisos explícitos.
4. Evaluar una conexión opcional a un modelo local o remoto, sin hacerla requisito para iniciar NEXO.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta [`LICENSE`](LICENSE) y [`LICENSE-NOTES.md`](LICENSE-NOTES.md).

---

<div align="center">
  <strong>NEXO CODE</strong><br>
  <sub>Hecho para crecer, módulo a módulo. ✳</sub>
</div>
