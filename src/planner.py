"""End-to-end Courier Planning Pipeline integrating Phases 1, 2, and 3."""

from typing import Dict, List, Tuple

from .graph import DeliveryGraph
from .knapsack import format_dp_table, knapsack_packing_plan
from .models import PackingPlan, Parcel, RoutePlan
from .routing import nearest_neighbor_tsp
from .sorting import merge_sort_parcels


class CourierPlanner:
    """Coordinates sorting, DP packing, Dijkstra shortest paths, and TSP routing."""

    def __init__(self, graph: DeliveryGraph, depot_id: str = "D0") -> None:
        self.graph = graph
        self.depot_id = depot_id

    def plan(
        self,
        parcels: List[Parcel],
        vehicle_capacity: int,
        keep_dp_table: bool = True,
    ) -> Tuple[PackingPlan, RoutePlan]:
        """Run the full courier planning workflow and return packing & route plans."""
        # Phase 2A: Sort parcels by priority (desc) and deadline (asc) using Merge Sort.
        sorted_parcels = merge_sort_parcels(parcels)

        # Phase 2B: Determine optimal subset of parcels using 0/1 Knapsack DP.
        packing_plan = knapsack_packing_plan(
            sorted_parcels=sorted_parcels,
            capacity=vehicle_capacity,
            keep_dp_table=keep_dp_table,
        )

        # Extract unique destination stops required for the packed parcels.
        required_stops = sorted({p.destination_id for p in packing_plan.selected_parcels})

        # Phase 3: Compute Dijkstra shortest paths + Nearest-Neighbor TSP tour.
        route_plan = nearest_neighbor_tsp(
            graph=self.graph,
            depot_id=self.depot_id,
            stops=required_stops,
        )

        return packing_plan, route_plan


def format_execution_report(
    parcels: List[Parcel],
    graph: DeliveryGraph,
    packing_plan: PackingPlan,
    route_plan: RoutePlan,
) -> str:
    """Generate a detailed, human-readable trace report covering Phases 1-3."""
    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("INTELLIGENT COURIER PLANNING SYSTEM - EXECUTION TRACE")
    lines.append("=" * 78)

    # Phase 1 summary
    lines.append("\n[PHASE 1] PROBLEM SETUP & GRAPH REPRESENTATION")
    lines.append(f"  Depot Node       : {route_plan.depot_id}")
    lines.append(f"  Total Nodes      : {len(graph.nodes)}")
    lines.append(f"  Incoming Parcels : {len(parcels)}")
    lines.append(f"  Vehicle Capacity : {packing_plan.capacity} kg")
    lines.append("\n  Customer Road Graph (Adjacency List):")
    lines.append(graph.format_adjacency_list())

    # Phase 2A: Merge Sort output
    lines.append("\n[PHASE 2A] PARCEL PRIORITIZATION (MERGE SORT: Priority DESC, Deadline ASC)")
    lines.append(
        f"  {'ID':<5} {'Dest':<6} {'Wt(kg)':>6} {'Value':>6} {'Priority':>8} {'Deadline(h)':>11}  {'Description'}"
    )
    lines.append("  " + "-" * 72)
    for p in packing_plan.sorted_parcels:
        lines.append(
            f"  {p.parcel_id:<5} {p.destination_id:<6} {p.weight:>6} {p.value:>6} "
            f"{p.priority:>8} {p.deadline:>11}  {p.description}"
        )

    # Phase 2B: DP Knapsack output + DP table
    lines.append("\n[PHASE 2B] OPTIMIZED PACKING PLAN (0/1 KNAPSACK DYNAMIC PROGRAMMING)")
    if packing_plan.dp_table:
        lines.append("  DP Table (rows = items after sorting, cols = weight capacity 0..W):")
        for table_line in format_dp_table(packing_plan.dp_table, packing_plan.sorted_parcels).splitlines():
            lines.append("  " + table_line)

    selected_ids = {p.parcel_id for p in packing_plan.selected_parcels}
    deferred = [p for p in packing_plan.sorted_parcels if p.parcel_id not in selected_ids]

    lines.append(f"\n  Selected Parcels ({len(packing_plan.selected_parcels)} items):")
    for p in packing_plan.selected_parcels:
        lines.append(
            f"    - {p.parcel_id} -> {p.destination_id} | weight={p.weight} kg, value={p.value}, "
            f"priority={p.priority}, deadline={p.deadline}h ({p.description})"
        )
    lines.append(
        f"  Packing Summary: Total Weight = {packing_plan.total_weight}/{packing_plan.capacity} kg "
        f"| Total Value = {packing_plan.total_value}"
    )
    if deferred:
        lines.append(
            "  Deferred Parcels (next trip): "
            + ", ".join(f"{p.parcel_id} ({p.weight} kg, val={p.value})" for p in deferred)
        )

    # Phase 3A: Dijkstra shortest paths from depot
    lines.append(f"\n[PHASE 3A] DIJKSTRA'S SHORTEST PATHS FROM DEPOT ({route_plan.depot_id})")
    for target_id, info in route_plan.shortest_paths_from_depot.items():
        path_str = " -> ".join(info["path"]) if info["path"] else "UNREACHABLE"
        lines.append(f"  {route_plan.depot_id} -> {target_id}: {info['distance']:.1f} km | Path: {path_str}")

    # Phase 3B: Nearest-Neighbor TSP route
    lines.append("\n[PHASE 3B] ORDERED DELIVERY ROUTE (NEAREST-NEIGHBOR TSP APPROXIMATION)")
    lines.append(f"  Required Stops : {', '.join(route_plan.stops_to_visit) if route_plan.stops_to_visit else 'None'}")
    lines.append(f"  Final Sequence : {' -> '.join(route_plan.ordered_route)}")
    lines.append("\n  Route Leg Breakdown:")

    parcels_by_stop: Dict[str, List[str]] = {}
    for p in packing_plan.selected_parcels:
        parcels_by_stop.setdefault(p.destination_id, []).append(p.parcel_id)

    for step_idx, leg in enumerate(route_plan.leg_details, start=1):
        road_str = " -> ".join(leg["road_path"])
        drop_info = ""
        if leg["to"] in parcels_by_stop:
            drop_info = f" [Deliver: {', '.join(parcels_by_stop[leg['to']])}]"
        elif leg["to"] == route_plan.depot_id:
            drop_info = " [Return to Depot]"
        lines.append(
            f"    Leg {step_idx}: {leg['from']} -> {leg['to']} "
            f"({leg['distance']:.1f} km via {road_str}){drop_info}"
        )

    lines.append(f"\n  TOTAL ROUTE LENGTH: {route_plan.total_distance:.1f} km")
    lines.append("=" * 78)
    return "\n".join(lines)
