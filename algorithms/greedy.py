
import heapq
from agent import get_neighbors, is_goal, make_initial_state
from heuristic import heuristic


def greedy(world, all_passengers: list) -> dict:

    start_passengers = [p for p in all_passengers if p == world.start]
    initial = make_initial_state(world.start, start_passengers)

    h0 = heuristic(initial, world.goal, all_passengers)

    # Heap: (h(n), contador_desempate, estado, camino)
    counter = 0
    heap = [(h0, counter, initial, [])]
    visited = {initial}
    nodes_expanded = 0

    while heap:
        h, _, state, path = heapq.heappop(heap)
        nodes_expanded += 1

        if is_goal(state, world.goal, all_passengers):
            return {
                "path": path,
                "nodes_expanded": nodes_expanded,
                "depth": len(path),
                "cost": None,
            }

        for new_state, move_cost, action in get_neighbors(world, state, all_passengers):
            if new_state not in visited:
                visited.add(new_state)
                h_val = heuristic(new_state, world.goal, all_passengers)
                counter += 1
                heapq.heappush(heap, (h_val, counter, new_state, path + [action]))

    return {
        "path": None,
        "nodes_expanded": nodes_expanded,
        "depth": 0,
        "cost": None,
    }
