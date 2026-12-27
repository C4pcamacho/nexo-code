# NEXO CODE — Cerebro inspirado en circuitos neuronales

## Referente científico

La inspiración conceptual es el modelo computacional del cerebro de *Drosophila* descrito por Shiu et al. en Nature (2024): una red de unidades neuronales conectadas, con señales que se propagan por conexiones ponderadas. El trabajo modeló un conectoma real; NEXO NO reproduce ese conectoma ni sus 125.000+ neuronas.

Referencias:
- Artículo: https://www.nature.com/articles/s41586-024-07763-9
- Código del modelo científico: https://github.com/philshiu/Drosophila_brain_model
- Conectoma FlyWire: https://flywire.ai/

## Qué tomamos

1. Unidades especializadas en lugar de una única función monolítica.
2. Conexiones dirigidas con pesos.
3. Activación que se propaga en varias rondas.
4. Circuitos pequeños que cooperan para convertir entradas en respuestas.
5. Validación de hipótesis mediante resultados observables.

## Qué NO copiamos

- No descargamos ni incluimos datos neuronales masivos.
- No afirmamos simular un cerebro biológico, consciencia o inteligencia humana.
- No entrenamos una red profunda ni reemplazamos un modelo de lenguaje.

## Circuito NEXO v1

`Percepción -> Comprensión -> Memoria -> Planificación -> Ingeniería -> Verificación -> Aprendizaje`

La unidad Protección recibe señales desde planificación e ingeniería y participa en la verificación. Las activaciones se calculan con pesos limitados y un número pequeño de rondas. El estado se guarda en SQLite. El feedback explícito del usuario ajusta ligeramente los pesos; no se aprende de forma autónoma a partir de texto no verificado.

## API

- `GET /api/brain/circuit`: nodos y conexiones actuales.
- `POST /api/brain/think` con `{"goal":"..."}`: activa el circuito, consulta memorias y devuelve un plan explicable.
- `POST /api/brain/feedback` con `{"goal":"...","helpful":true,"note":"..."}`: ajusta pesos de forma acotada.
- `GET /api/brain/feedback`: historial reciente.

## Límites de seguridad

Este cerebro solo recomienda. `can_execute` siempre es falso. No escribe archivos, ejecuta comandos, hace commits ni modifica ramas. Una fase posterior podrá preparar cambios en una rama aislada, con diff, pruebas y aprobación humana.
