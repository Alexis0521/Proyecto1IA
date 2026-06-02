def manhattan(a: tuple, b: tuple) -> int:
    "Distancia Manhattan entre dos puntos (fila, col)."
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def heuristic(state: tuple, goal: tuple, all_passengers: list) -> int:
    row, col, picked = state
    pos = (row, col)

    # Pasajeros que aún no han sido recogidos
    pending = [p for p in all_passengers if p not in picked]

    if not pending:
        # Solo falta llegar al destino
        return manhattan(pos, goal)

    # Distancia al pasajero más cercano desde la posición actual
    dist_to_nearest = min(manhattan(pos, p) for p in pending)

    # Distancia mínima desde cualquier pasajero pendiente al destino
    dist_to_goal = min(manhattan(p, goal) for p in pending)

    return dist_to_nearest + dist_to_goal


def null_heuristic(state: tuple, goal: tuple, all_passengers: list) -> int:
    "Heurística nula (h=0). Convierte A* en Costo Uniforme."
    return 0
