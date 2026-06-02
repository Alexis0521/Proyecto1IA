from collections import deque
from agent import get_neighbors, is_goal, make_initial_state


def bfs(world, all_passengers: list) -> dict:

    # Recoger pasajeros que estén en la posición de inicio
    start_passengers = [p for p in all_passengers if p == world.start]
    initial = make_initial_state(world.start, start_passengers)

    # Cola: (estado, camino_de_acciones)
    queue = deque()
    queue.append((initial, []))

    visited = {initial}
    nodes_expanded = 0

    while queue:
        state, path = queue.popleft()
        nodes_expanded += 1

        if is_goal(state, world.goal, all_passengers):
            return {
                "path": path,
                "nodes_expanded": nodes_expanded,
                "depth": len(path),
                "cost": None,  # BFS no calcula costo
            }

        for new_state, cost, action in get_neighbors(world, state, all_passengers):
            if new_state not in visited:
                visited.add(new_state)
                queue.append((new_state, path + [action]))

    # Sin solución
    return {
        "path": None,
        "nodes_expanded": nodes_expanded,
        "depth": 0,
        "cost": None,
    }
