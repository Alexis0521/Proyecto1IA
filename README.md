# Robotaxi Zoox

## Autor

Orlando Alexis Rengifo Mejía

Proyecto desarrollado para la asignatura Inteligencia Artificial.
Universidad del Valle.
**Proyecto 1 – Inteligencia Artificial | Universidad del Valle**

## Descripción
Simulador del robotaxi Zoox que utiliza algoritmos de búsqueda para recoger
pasajeros en una cuadrícula de ciudad y llevarlos a un destino común.

---

## Estructura del proyecto
```
robotaxi/
├── main.py              # Punto de entrada → ejecuta la app
├── world.py             # Carga y representa el mundo (matriz)
├── agent.py             # Estado del agente + lógica de movimiento
├── heuristic.py         # Heurística Manhattan (admisible)
├── gui.py               # Interfaz gráfica con pygame
├── requirements.txt     # Dependencias
├── algorithms/
│   ├── __init__.py
│   ├── bfs.py           # Búsqueda por Amplitud
│   ├── ucs.py           # Costo Uniforme
│   ├── dfs.py           # Profundidad (evitando ciclos)
│   ├── greedy.py        # Búsqueda Avara
│   └── astar.py         # A*
└── worlds/
    └── world1.txt       # Mundo de ejemplo del PDF
```

---

## Instalación

### 1. Crear entorno virtual (recomendado)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecutar
```bash
python main.py
```

---

## Formato del archivo de mundo (.txt)
Cada celda separada por espacio:

| Valor | Significado |
|-------|-------------|
| `0`   | Vía libre (costo 1) |
| `1`   | Muro (no transitable) |
| `2`   | Punto de partida del vehículo |
| `3`   | Flujo vehicular alto (costo 7) |
| `4`   | Pasajero |
| `5`   | Destino |

---

## Algoritmos implementados

| Categoría     | Algoritmo              | Óptimo | Costo |
|---------------|------------------------|--------|-------|
| No informada  | Amplitud (BFS)         | Sí*    | No    |
| No informada  | Costo Uniforme (UCS)   | Sí     | Sí    |
| No informada  | Profundidad (DFS)      | No     | No    |
| Informada     | Avara (Greedy)         | No     | No    |
| Informada     | A*                     | Sí     | Sí    |

*Óptimo solo cuando todos los costos son iguales.

---


