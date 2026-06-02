# Movimientos posibles: (delta_fila, delta_col, nombre)
MOVES = [
    (-1,  0, "arriba"),
    ( 1,  0, "abajo"),
    ( 0, -1, "izquierda"),
    ( 0,  1, "derecha"),
]


def make_initial_state(start: tuple, passengers_on_start: list) -> tuple:
    picked = frozenset(passengers_on_start)
    return (start[0], start[1], picked)


def get_neighbors(world, state: tuple, all_passengers: list) -> list:
    row, col, picked = state
    neighbors = []

    for dr, dc, action in MOVES:
        nr, nc = row + dr, col + dc

        if not world.is_within_bounds(nr, nc):
            continue
        if world.is_wall(nr, nc):
            continue

        cost = world.move_cost(nr, nc)

        # Recoger pasajero si está en la nueva casilla
        new_picked = set(picked)
        if (nr, nc) in all_passengers:
            new_picked.add((nr, nc))

        new_state = (nr, nc, frozenset(new_picked))
        neighbors.append((new_state, cost, action))

    return neighbors


def is_goal(state: tuple, goal: tuple, all_passengers: list) -> bool:
    row, col, picked = state
    return (row, col) == goal and picked == frozenset(all_passengers)


def passengers_on_cell(position: tuple, all_passengers: list) -> list:
    "Retorna los pasajeros que están exactamente en 'position'."
    return [p for p in all_passengers if p == position]
