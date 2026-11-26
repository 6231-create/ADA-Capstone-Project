"""Phase 4 & 5: Performance Benchmarking and Visualization Charts."""

import csv
import gc
import os
import statistics
import time
from dataclasses import dataclass
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .dataset import generate_synthetic_dataset
from .graph import DeliveryGraph
from .knapsack import knapsack_packing_plan
from .models import PackingPlan, RoutePlan
from .routing import build_nearest_neighbor_route, compute_shortest_path_matrix
from .sorting import merge_sort_parcels


@dataclass
class BenchmarkResult:
    """Recorded runtime metrics (in milliseconds) for one dataset configuration."""

    label: str
    num_nodes: int
    num_parcels: int
    capacity: int
    selected_count: int
    stops_visited: int
    sort_ms: float
    knapsack_ms: float
    dijkstra_ms: float
    tsp_ms: float
    total_ms: float
    route_distance_km: float


DEFAULT_SCENARIOS = [
    ("Tiny (N=20, V=10, W=30)", 10, 20, 30),
    ("Small (N=100, V=30, W=100)", 30, 100, 100),
    ("Medium (N=500, V=100, W=300)", 100, 500, 300),
    ("Large (N=1500, V=250, W=600)", 250, 1500, 600),
    ("XLarge (N=3000, V=500, W=1000)", 500, 3000, 1000),
]


def run_benchmarks(output_dir: str) -> List[BenchmarkResult]:
    """Run scaling experiments across small-to-xlarge datasets and export CSV + PNG charts."""
    os.makedirs(output_dir, exist_ok=True)
    results: List[BenchmarkResult] = []

    for idx, (label, num_nodes, num_parcels, capacity) in enumerate(DEFAULT_SCENARIOS):
        graph, parcels, cap = generate_synthetic_dataset(
            num_nodes=num_nodes,
            num_parcels=num_parcels,
            vehicle_capacity=capacity,
            seed=100 + idx,
        )

        # Run 3 trials per scenario and record median timings to avoid OS/GC jitter spikes
        sort_samples: List[float] = []
        knap_samples: List[float] = []
        dijk_samples: List[float] = []
        tsp_samples: List[float] = []

        for _ in range(3):
            gc.collect()

            t0 = time.perf_counter()
            sorted_parcels = merge_sort_parcels(parcels)
            t1 = time.perf_counter()

            packing_plan = knapsack_packing_plan(sorted_parcels, cap, keep_dp_table=True)
            t2 = time.perf_counter()

            unique_stops = sorted({p.destination_id for p in packing_plan.selected_parcels})
            required_nodes = ["D0"] + [s for s in unique_stops if s != "D0"]
            dist_matrix, pred_matrix = compute_shortest_path_matrix(graph, required_nodes)
            t3 = time.perf_counter()

            route_plan = build_nearest_neighbor_route(
                graph=graph,
                depot_id="D0",
                unique_stops=unique_stops,
                dist_matrix=dist_matrix,
                pred_matrix=pred_matrix,
            )
            t4 = time.perf_counter()

            sort_samples.append((t1 - t0) * 1000.0)
            knap_samples.append((t2 - t1) * 1000.0)
            dijk_samples.append((t3 - t2) * 1000.0)
            tsp_samples.append((t4 - t3) * 1000.0)

        sort_ms = statistics.median(sort_samples)
        knapsack_ms = statistics.median(knap_samples)
        dijkstra_ms = statistics.median(dijk_samples)
        tsp_ms = statistics.median(tsp_samples)

        results.append(
            BenchmarkResult(
                label=label,
                num_nodes=num_nodes,
                num_parcels=num_parcels,
                capacity=cap,
                selected_count=len(packing_plan.selected_parcels),
                stops_visited=len(route_plan.stops_to_visit),
                sort_ms=sort_ms,
                knapsack_ms=knapsack_ms,
                dijkstra_ms=dijkstra_ms,
                tsp_ms=tsp_ms,
                total_ms=sort_ms + knapsack_ms + dijkstra_ms + tsp_ms,
                route_distance_km=route_plan.total_distance,
            )
        )

    csv_path = os.path.join(output_dir, "benchmark_results.csv")
    _save_csv(results, csv_path)

    chart_path = os.path.join(output_dir, "runtime_chart.png")
    _plot_runtime_chart(results, chart_path)

    return results


def _save_csv(results: List[BenchmarkResult], csv_path: str) -> None:
    """Persist benchmark timings to CSV for easy inspection and reporting."""
    fieldnames = [
        "label",
        "num_nodes",
        "num_parcels",
        "capacity",
        "selected_count",
        "stops_visited",
        "sort_ms",
        "knapsack_ms",
        "dijkstra_ms",
        "tsp_ms",
        "total_ms",
        "route_distance_km",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(
                {
                    "label": r.label,
                    "num_nodes": r.num_nodes,
                    "num_parcels": r.num_parcels,
                    "capacity": r.capacity,
                    "selected_count": r.selected_count,
                    "stops_visited": r.stops_visited,
                    "sort_ms": f"{r.sort_ms:.3f}",
                    "knapsack_ms": f"{r.knapsack_ms:.3f}",
                    "dijkstra_ms": f"{r.dijkstra_ms:.3f}",
                    "tsp_ms": f"{r.tsp_ms:.3f}",
                    "total_ms": f"{r.total_ms:.3f}",
                    "route_distance_km": f"{r.route_distance_km:.2f}",
                }
            )


def _plot_runtime_chart(results: List[BenchmarkResult], chart_path: str) -> None:
    """Create a 2-panel runtime scaling & step breakdown chart."""
    x_labels = [f"N={r.num_parcels}\nV={r.num_nodes}\nW={r.capacity}" for r in results]
    x = list(range(len(results)))

    sort_times = [r.sort_ms for r in results]
    knap_times = [r.knapsack_ms for r in results]
    dijk_times = [r.dijkstra_ms for r in results]
    tsp_times = [r.tsp_ms for r in results]
    totals = [r.total_ms for r in results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150)

    # Panel 1: Line chart showing how each algorithm scales with dataset size
    ax1.plot(x, sort_times, marker="o", linewidth=2, label="Merge Sort O(N log N)")
    ax1.plot(x, knap_times, marker="s", linewidth=2, label="0/1 Knapsack DP O(N·W)")
    ax1.plot(x, dijk_times, marker="^", linewidth=2, label="Dijkstra All-Stops O(K(V+E)log V)")
    ax1.plot(x, tsp_times, marker="d", linewidth=2, label="Nearest-Neighbor TSP O(K²)")
    ax1.plot(x, totals, marker="*", linewidth=2.2, linestyle="--", color="#222222", label="Total Pipeline")
    ax1.set_xticks(x)
    ax1.set_xticklabels(x_labels, fontsize=8.5)
    ax1.set_ylabel("Runtime (milliseconds)")
    ax1.set_title("Phase 4: Algorithm Scaling Across Input Sizes")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(fontsize=8, loc="upper left")

    # Panel 2: Stacked bar breakdown of step share (percentage of total runtime)
    sort_pct = [100.0 * r.sort_ms / r.total_ms if r.total_ms else 0 for r in results]
    knap_pct = [100.0 * r.knapsack_ms / r.total_ms if r.total_ms else 0 for r in results]
    dijk_pct = [100.0 * r.dijkstra_ms / r.total_ms if r.total_ms else 0 for r in results]
    tsp_pct = [100.0 * r.tsp_ms / r.total_ms if r.total_ms else 0 for r in results]

    ax2.bar(x, sort_pct, label="Merge Sort")
    ax2.bar(x, knap_pct, bottom=sort_pct, label="0/1 Knapsack DP")
    bottom_dijk = [s + k for s, k in zip(sort_pct, knap_pct)]
    ax2.bar(x, dijk_pct, bottom=bottom_dijk, label="Dijkstra")
    bottom_tsp = [b + d for b, d in zip(bottom_dijk, dijk_pct)]
    ax2.bar(x, tsp_pct, bottom=bottom_tsp, label="Nearest-Neighbor TSP")

    ax2.set_xticks(x)
    ax2.set_xticklabels(x_labels, fontsize=8.5)
    ax2.set_ylabel("Share of Total Runtime (%)")
    ax2.set_ylim(0, 105)
    ax2.set_title("Relative Cost Breakdown by Major Step")
    ax2.grid(True, axis="y", linestyle=":", alpha=0.6)
    ax2.legend(fontsize=8, loc="lower right")

    fig.tight_layout()
    fig.savefig(chart_path, bbox_inches="tight")
    plt.close(fig)


def plot_demo_route(
    graph: DeliveryGraph,
    packing_plan: PackingPlan,
    route_plan: RoutePlan,
    output_path: str,
) -> None:
    """Visualize the customer road graph and the selected delivery tour for Phase 5."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig, ax = plt.subplots(figsize=(8.5, 6.5), dpi=150)

    # 1. Draw all road edges lightly in gray
    drawn_edges = set()
    for u, neighbors in graph.adj.items():
        pu = graph.nodes[u]
        for v, dist in neighbors:
            key = tuple(sorted((u, v)))
            if key in drawn_edges:
                continue
            drawn_edges.add(key)
            pv = graph.nodes[v]
            ax.plot([pu.x, pv.x], [pu.y, pv.y], color="#cbd5e1", linewidth=1.6, zorder=1)
            mx, my = (pu.x + pv.x) / 2, (pu.y + pv.y) / 2
            ax.text(mx, my, f"{dist:.1f}", fontsize=7.5, color="#64748b", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))

    # 2. Highlight the TSP road legs with directional arrows
    label_offsets: Dict[tuple, int] = {}
    for leg_idx, leg in enumerate(route_plan.leg_details, start=1):
        road = leg["road_path"]
        for i in range(len(road) - 1):
            p1 = graph.nodes[road[i]]
            p2 = graph.nodes[road[i + 1]]
            edge_key = tuple(sorted((road[i], road[i + 1])))
            seen_count = label_offsets.get(edge_key, 0)
            label_offsets[edge_key] = seen_count + 1
            rad = 0.08 if seen_count > 0 else 0.0
            ax.annotate(
                "",
                xy=(p2.x, p2.y),
                xytext=(p1.x, p1.y),
                arrowprops=dict(
                    arrowstyle="-|>",
                    color="#2563eb",
                    lw=2.2,
                    shrinkA=10,
                    shrinkB=10,
                    connectionstyle=f"arc3,rad={rad}",
                ),
                zorder=2,
            )
            # Label leg order near midpoint, offset cleanly if edge is traversed twice
            if i == 0:
                offset_x = -0.35 if seen_count > 0 else 0.30
                offset_y = -0.25 if seen_count > 0 else 0.25
                ax.text(
                    (p1.x + p2.x) / 2 + offset_x,
                    (p1.y + p2.y) / 2 + offset_y,
                    f"#{leg_idx}",
                    fontsize=8.5,
                    fontweight="bold",
                    color="#1d4ed8",
                    bbox=dict(boxstyle="round,pad=0.15", fc="#eff6ff", ec="#93c5fd", alpha=0.9),
                    zorder=4,
                )

    # 3. Draw nodes (Depot vs Visited Stops vs Skipped Stops)
    visited_stops = set(route_plan.stops_to_visit)
    parcels_per_node: Dict[str, List[str]] = {}
    for p in packing_plan.selected_parcels:
        parcels_per_node.setdefault(p.destination_id, []).append(p.parcel_id)

    for nid, pt in graph.nodes.items():
        if nid == route_plan.depot_id:
            color, marker, size = "#dc2626", "s", 170
            label_extra = " (Depot)"
        elif nid in visited_stops:
            color, marker, size = "#16a34a", "o", 140
            label_extra = f"\n[{', '.join(parcels_per_node.get(nid, []))}]"
        else:
            color, marker, size = "#94a3b8", "o", 100
            label_extra = "\n(no packed parcel)"

        ax.scatter([pt.x], [pt.y], c=color, marker=marker, s=size, edgecolors="white", linewidths=1.5, zorder=3)
        ax.text(
            pt.x,
            pt.y + 0.35,
            f"{nid}: {pt.name}{label_extra}",
            fontsize=8,
            ha="center",
            va="bottom",
            fontweight="bold" if nid == route_plan.depot_id or nid in visited_stops else "normal",
            color="#0f172a",
            zorder=5,
        )

    route_str = " -> ".join(route_plan.ordered_route)
    ax.set_title(
        f"Phase 3 & 5: Planned Delivery Route ({route_plan.total_distance:.1f} km)\n{route_str}",
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("X Coordinate (km grid)")
    ax.set_ylabel("Y Coordinate (km grid)")
    ax.margins(0.15)
    ax.grid(True, linestyle=":", alpha=0.45)

    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)


def format_benchmark_table(results: List[BenchmarkResult]) -> str:
    """Format Phase 4 benchmark timings as an aligned text table."""
    lines = [
        "=" * 94,
        "PHASE 4: PERFORMANCE TESTING ACROSS MULTIPLE INPUT SIZES",
        "=" * 94,
        f"{'Dataset':<30} {'Stops':>5} {'Sort(ms)':>9} {'DP(ms)':>9} {'Dijk(ms)':>9} {'TSP(ms)':>9} {'Total(ms)':>10}",
        "-" * 94,
    ]
    for r in results:
        lines.append(
            f"{r.label:<30} {r.stops_visited:>5} {r.sort_ms:>9.3f} {r.knapsack_ms:>9.3f} "
            f"{r.dijkstra_ms:>9.3f} {r.tsp_ms:>9.3f} {r.total_ms:>10.3f}"
        )
    lines.append("=" * 94)
    return "\n".join(lines)
