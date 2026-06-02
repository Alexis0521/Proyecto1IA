import heapq
from agent import get_neighbors, is_goal, make_initial_state


def ucs(world, all_passengers: list) -> dict:

    start_passengers = [p for p in all_passengers if p == world.start]
    initial = make_initial_state(world.start, start_passengers)

    # Heap: (costo_acumulado, contador_desempate, estado, camino)
    counter = 0
    heap = [(0, counter, initial, [])]
    visited = {}  # estado -> menor costo conocido
    nodes_expanded = 0

    while heap:
        cost, _, state, path = heapq.heappop(heap)

        # Si ya visitamos este estado con menor o igual costo, ignorar
        if state in visited and visited[state] <= cost:
            continue

        visited[state] = cost
        nodes_expanded += 1

        if is_goal(state, world.goal, all_passengers):
            return {
                "path": path,
                "nodes_expanded": nodes_expanded,
                "depth": len(path),
                "cost": cost,
            }

        for new_state, move_cost, action in get_neighbors(world, state, all_passengers):
            new_cost = cost + move_cost
            if new_state not in visited or visited[new_state] > new_cost:
                counter += 1
                heapq.heappush(heap, (new_cost, counter, new_state, path + [action]))

    return {
        "path": None,
        "nodes_expanded": nodes_expanded,
        "depth": 0,
        "cost": None,
    }
