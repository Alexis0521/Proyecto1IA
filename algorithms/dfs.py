
from agent import get_neighbors, is_goal, make_initial_state


def dfs(world, all_passengers: list) -> dict:

    start_passengers = [p for p in all_passengers if p == world.start]
    initial = make_initial_state(world.start, start_passengers)

    # Pila: (estado, camino)
    stack = [(initial, [])]
    visited = {initial}
    nodes_expanded = 0

    while stack:
        state, path = stack.pop()
        nodes_expanded += 1

        if is_goal(state, world.goal, all_passengers):
            return {
                "path": path,
                "nodes_expanded": nodes_expanded,
                "depth": len(path),
                "cost": None,
            }

        for new_state, cost, action in get_neighbors(world, state, all_passengers):
            if new_state not in visited:
                visited.add(new_state)
                stack.append((new_state, path + [action]))

    return {
        "path": None,
        "nodes_expanded": nodes_expanded,
        "depth": 0,
        "cost": None,
    }
