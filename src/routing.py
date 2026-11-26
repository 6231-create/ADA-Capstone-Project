"""Phase 3B: Route Planning via Dijkstra All-Pairs Shortest Paths + Nearest-Neighbor TSP."""

from typing import Dict, List, Optional, Set, Tuple

from .graph import DeliveryGraph
from .models import RoutePlan


def compute_shortest_path_matrix(
    graph: DeliveryGraph,
    required_nodes: List[str],
) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict[str, Optional[str]]]]:
    """Run Dijkstra's algorithm from every required node to build distance & predecessor matrices."""
    dist_matrix: Dict[str, Dict[str, float]] = {}
    pred_matrix: Dict[str, Dict[str, Optional[str]]] = {}
    for node in required_nodes:
        dists, preds = graph.dijkstra(node)
        dist_matrix[node] = dists
        pred_matrix[node] = preds
    return dist_matrix, pred_matrix


def build_nearest_neighbor_route(
    graph: DeliveryGraph,
    depot_id: str,
    unique_stops: List[str],
    dist_matrix: Dict[str, Dict[str, float]],
    pred_matrix: Dict[str, Dict[str, Optional[str]]],
) -> RoutePlan:
    """Construct a Nearest-Neighbor TSP tour using precomputed Dijkstra matrices."""
    shortest_paths_from_depot: Dict[str, Dict[str, object]] = {}
    depot_dists = dist_matrix[depot_id]
    depot_preds = pred_matrix[depot_id]
    for node_id in sorted(graph.nodes):
        if node_id == depot_id:
            continue
        d = depot_dists[node_id]
        path = (
            DeliveryGraph.reconstruct_path(depot_preds, depot_id, node_id)
            if d < float("inf")
            else []
        )
        shortest_paths_from_depot[node_id] = {
            "distance": d,
            "path": path,
        }

    unvisited: Set[str] = set(unique_stops)
    ordered_route: List[str] = [depot_id]
    current = depot_id

    while unvisited:
        # Select closest unvisited stop; break ties lexicographically for determinism.
        next_stop: Optional[str] = None
        best_dist = float("inf")
        for candidate in sorted(unvisited):
            d = dist_matrix[current][candidate]
            if d < best_dist:
                best_dist = d
                next_stop = candidate

        if next_stop is None or best_dist == float("inf"):
            raise ValueError(
                f"Graph is disconnected: cannot reach remaining stops {sorted(unvisited)} from '{current}'."
            )

        ordered_route.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop

    # Return to the depot to complete the tour when at least one stop was visited.
    if unique_stops:
        return_dist = dist_matrix[current][depot_id]
        if return_dist == float("inf"):
            raise ValueError(f"Cannot return to depot '{depot_id}' from '{current}'.")
        ordered_route.append(depot_id)

    # Expand each consecutive stop pair into its exact Dijkstra road path.
    leg_details: List[Dict[str, object]] = []
    total_distance = 0.0
    for idx in range(len(ordered_route) - 1):
        u = ordered_route[idx]
        v = ordered_route[idx + 1]
        leg_dist = dist_matrix[u][v]
        road_path = DeliveryGraph.reconstruct_path(pred_matrix[u], u, v)
        total_distance += leg_dist
        leg_details.append(
            {
                "from": u,
                "to": v,
                "distance": leg_dist,
                "road_path": road_path,
            }
        )

    return RoutePlan(
        depot_id=depot_id,
        stops_to_visit=unique_stops,
        ordered_route=ordered_route,
        leg_details=leg_details,
        total_distance=total_distance,
        shortest_paths_from_depot=shortest_paths_from_depot,
    )


def nearest_neighbor_tsp(
    graph: DeliveryGraph,
    depot_id: str,
    stops: List[str],
) -> RoutePlan:
    """Plan an ordered delivery tour starting and ending at depot_id."""
    unique_stops = sorted({s for s in stops if s != depot_id})
    required_nodes = [depot_id] + unique_stops
    dist_matrix, pred_matrix = compute_shortest_path_matrix(graph, required_nodes)
    return build_nearest_neighbor_route(graph, depot_id, unique_stops, dist_matrix, pred_matrix)
