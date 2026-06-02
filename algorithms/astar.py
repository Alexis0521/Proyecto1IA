import heapq
from agent import get_neighbors, is_goal, make_initial_state
from heuristic import heuristic


def astar(world, all_passengers: list) -> dict:

    start_passengers = [p for p in all_passengers if p == world.start]
    initial = make_initial_state(world.start, start_passengers)

    g0 = 0
    h0 = heuristic(initial, world.goal, all_passengers)
    f0 = g0 + h0

    # Heap: (f(n), contador_desempate, g(n), estado, camino)
    counter = 0
    heap = [(f0, counter, g0, initial, [])]

    # g_cost[estado] = menor costo g conocido para llegar a ese estado
    g_cost = {initial: 0}
    nodes_expanded = 0

    while heap:
        f, _, g, state, path = heapq.heappop(heap)

        # Descartar si ya encontramos un camino más barato a este estado
        if g > g_cost.get(state, float("inf")):
            continue

        nodes_expanded += 1

        if is_goal(state, world.goal, all_passengers):
            return {
                "path": path,
                "nodes_expanded": nodes_expanded,
                "depth": len(path),
                "cost": g,
            }

        for new_state, move_cost, action in get_neighbors(world, state, all_passengers):
            new_g = g + move_cost
            if new_g < g_cost.get(new_state, float("inf")):
                g_cost[new_state] = new_g
                h_val = heuristic(new_state, world.goal, all_passengers)
                new_f = new_g + h_val
                counter += 1
                heapq.heappush(heap, (new_f, counter, new_g, new_state, path + [action]))

    return {
        "path": None,
        "nodes_expanded": nodes_expanded,
        "depth": 0,
        "cost": None,
    }
