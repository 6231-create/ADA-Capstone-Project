"""Sample and synthetic datasets for demonstration (Phases 1-3) and benchmarking (Phase 4)."""

import math
import random
from typing import List, Tuple

from .graph import DeliveryGraph
from .models import DeliveryPoint, Parcel


def build_demo_dataset() -> Tuple[DeliveryGraph, List[Parcel], int]:
    """Create a realistic, deterministic 8-node city courier scenario.

    Returns:
        graph: Weighted road network with 1 depot (D0) and 7 customer zones (C1..C7).
        parcels: 10 pending parcels with varied weights, values, priorities, deadlines.
        vehicle_capacity: 20 kg capacity so DP makes meaningful trade-offs and fits a crisp DP table.
    """
    graph = DeliveryGraph()
    points = [
        DeliveryPoint("D0", "Central Depot", 5.0, 5.0),
        DeliveryPoint("C1", "Downtown Plaza", 3.0, 7.5),
        DeliveryPoint("C2", "Tech Park", 7.5, 8.0),
        DeliveryPoint("C3", "Harbor Warehouse", 9.0, 4.5),
        DeliveryPoint("C4", "University Campus", 2.0, 3.0),
        DeliveryPoint("C5", "Midtown Market", 5.5, 2.0),
        DeliveryPoint("C6", "Suburban Heights", 8.5, 1.5),
        DeliveryPoint("C7", "Medical District", 4.5, 9.0),
    ]
    for pt in points:
        graph.add_node(pt)

    # Undirected weighted road segments (distances in km)
    edges = [
        ("D0", "C1", 3.2),
        ("D0", "C2", 4.0),
        ("D0", "C4", 3.6),
        ("D0", "C5", 3.1),
        ("C1", "C4", 4.6),
        ("C1", "C7", 2.1),
        ("C2", "C3", 3.8),
        ("C2", "C7", 3.3),
        ("C3", "C5", 4.4),
        ("C3", "C6", 3.1),
        ("C4", "C5", 3.7),
        ("C5", "C6", 3.4),
        ("C1", "C2", 4.5),
    ]
    for u, v, d in edges:
        graph.add_edge(u, v, d)

    parcels = [
        Parcel("P01", "C7", weight=4, value=45, deadline=2, priority=5, description="Lab Diagnostics Kit"),
        Parcel("P02", "C2", weight=6, value=50, deadline=3, priority=5, description="Server Rack Module"),
        Parcel("P03", "C1", weight=3, value=30, deadline=4, priority=4, description="Legal Contracts"),
        Parcel("P04", "C3", weight=8, value=55, deadline=6, priority=3, description="Industrial Valves"),
        Parcel("P05", "C4", weight=5, value=40, deadline=3, priority=4, description="Microscope Optics"),
        Parcel("P06", "C5", weight=2, value=22, deadline=5, priority=3, description="Bakery Supplies"),
        Parcel("P07", "C6", weight=7, value=48, deadline=8, priority=2, description="Home Appliance"),
        Parcel("P08", "C2", weight=3, value=28, deadline=4, priority=4, description="Network Switch"),
        Parcel("P09", "C1", weight=5, value=32, deadline=7, priority=2, description="Office Stationery"),
        Parcel("P10", "C5", weight=4, value=36, deadline=3, priority=4, description="Pharmacy Order"),
    ]

    vehicle_capacity = 20
    return graph, parcels, vehicle_capacity


def generate_synthetic_dataset(
    num_nodes: int,
    num_parcels: int,
    vehicle_capacity: int,
    seed: int = 42,
) -> Tuple[DeliveryGraph, List[Parcel], int]:
    """Generate a connected weighted graph and random parcel backlog for Phase 4 scaling tests.

    Connectivity is guaranteed via a random spanning chain/tree, plus extra random shortcut edges
    so Dijkstra explores realistic sparse road topologies.
    """
    rng = random.Random(seed)
    graph = DeliveryGraph()

    # Create Depot D0 and customer nodes C1..C(num_nodes-1)
    graph.add_node(DeliveryPoint("D0", "Depot", 50.0, 50.0))
    node_ids = ["D0"]
    for i in range(1, num_nodes):
        nid = f"C{i}"
        node_ids.append(nid)
        graph.add_node(DeliveryPoint(nid, f"Customer {i}", rng.uniform(0, 100), rng.uniform(0, 100)))

    def euclid(a: str, b: str) -> float:
        pa, pb = graph.nodes[a], graph.nodes[b]
        # Multiply Euclidean distance by a small road-detour factor >= 1.0
        return round(math.hypot(pa.x - pb.x, pa.y - pb.y) * rng.uniform(1.05, 1.35), 2)

    existing_edges = set()

    def add_unique_edge(u: str, v: str) -> None:
        key = tuple(sorted((u, v)))
        if u != v and key not in existing_edges:
            existing_edges.add(key)
            graph.add_edge(u, v, max(0.5, euclid(u, v)))

    # 1. Spanning tree to guarantee full graph connectivity
    for idx in range(1, num_nodes):
        parent_idx = rng.randint(0, idx - 1)
        add_unique_edge(node_ids[parent_idx], node_ids[idx])

    # 2. Extra sparse road connections (~2x nodes extra edges)
    target_extra = num_nodes * 2
    attempts = 0
    while len(existing_edges) < (num_nodes - 1) + target_extra and attempts < target_extra * 5:
        u, v = rng.sample(node_ids, 2)
        add_unique_edge(u, v)
        attempts += 1

    # Generate parcels distributed across customer nodes C1..C(num_nodes-1)
    customer_ids = node_ids[1:]
    parcels: List[Parcel] = []
    for idx in range(1, num_parcels + 1):
        dest = rng.choice(customer_ids)
        weight = rng.randint(1, max(2, min(15, vehicle_capacity // 4)))
        priority = rng.randint(1, 5)
        deadline = rng.randint(1, 24)
        value = priority * 10 + rng.randint(5, 30)
        parcels.append(
            Parcel(
                parcel_id=f"P{idx:03d}",
                destination_id=dest,
                weight=weight,
                value=value,
                deadline=deadline,
                priority=priority,
                description=f"Parcel {idx}",
            )
        )

    return graph, parcels, vehicle_capacity
