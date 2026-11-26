"""Phase 3A: Customer Road Network Graph and Dijkstra's Shortest Path Algorithm."""

import heapq
from typing import Dict, List, Optional, Tuple

from .models import DeliveryPoint


class DeliveryGraph:
    """Weighted undirected graph representing delivery points and road distances."""

    def __init__(self) -> None:
        self.nodes: Dict[str, DeliveryPoint] = {}
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, point: DeliveryPoint) -> None:
        """Register a delivery point or depot vertex in the graph."""
        self.nodes[point.node_id] = point
        self.adj.setdefault(point.node_id, [])

    def add_edge(self, u: str, v: str, distance: float, bidirectional: bool = True) -> None:
        """Add a non-negative weighted road segment between u and v."""
        if distance < 0:
            raise ValueError(f"Road distance must be non-negative, got {distance}.")
        if u not in self.nodes or v not in self.nodes:
            raise KeyError(f"Both nodes ({u}, {v}) must be added before adding an edge.")

        self.adj[u].append((v, float(distance)))
        if bidirectional and u != v:
            self.adj[v].append((u, float(distance)))

    def dijkstra(self, source: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
        """Compute shortest-path distances from source to all reachable nodes.

        Uses a binary min-heap priority queue in O((V + E) log V) time.

        Returns:
            distances: Mapping of node_id -> shortest distance from source.
            predecessors: Mapping of node_id -> previous node along shortest path.
        """
        if source not in self.nodes:
            raise KeyError(f"Source node '{source}' does not exist in graph.")

        distances: Dict[str, float] = {node_id: float("inf") for node_id in self.nodes}
        predecessors: Dict[str, Optional[str]] = {node_id: None for node_id in self.nodes}
        distances[source] = 0.0

        # Priority queue entries: (current_distance, node_id)
        min_heap: List[Tuple[float, str]] = [(0.0, source)]

        while min_heap:
            curr_dist, u = heapq.heappop(min_heap)

            # Skip stale heap entries when a shorter path was already processed.
            if curr_dist > distances[u]:
                continue

            for neighbor, weight in self.adj[u]:
                candidate_dist = curr_dist + weight
                if candidate_dist < distances[neighbor]:
                    distances[neighbor] = candidate_dist
                    predecessors[neighbor] = u
                    heapq.heappush(min_heap, (candidate_dist, neighbor))

        return distances, predecessors

    @staticmethod
    def reconstruct_path(
        predecessors: Dict[str, Optional[str]],
        source: str,
        target: str,
    ) -> List[str]:
        """Reconstruct the shortest path from source to target using predecessors."""
        if source == target:
            return [source]

        path: List[str] = []
        current: Optional[str] = target
        while current is not None:
            path.append(current)
            if current == source:
                break
            current = predecessors[current]

        if not path or path[-1] != source:
            raise ValueError(f"No path exists from '{source}' to '{target}'.")

        path.reverse()
        return path

    def format_adjacency_list(self) -> str:
        """Return a readable string representation of the graph adjacency list."""
        lines: List[str] = []
        for node_id in sorted(self.nodes):
            point = self.nodes[node_id]
            neighbors = ", ".join(f"{nbr} ({dist:.1f} km)" for nbr, dist in self.adj[node_id])
            lines.append(f"  {node_id} [{point.name}]: {neighbors}")
        return "\n".join(lines)
