"""Main CLI entry point for the Intelligent Courier Planning System Capstone."""

import os

from src.benchmark import format_benchmark_table, plot_demo_route, run_benchmarks
from src.dataset import build_demo_dataset
from src.planner import CourierPlanner, format_execution_report


def main() -> None:
    """Run Phases 1-3 demonstration and Phase 4 performance benchmarks."""
    project_root = os.path.dirname(os.path.abspath(__file__))
    outputs_dir = os.path.join(project_root, "outputs")
    os.makedirs(outputs_dir, exist_ok=True)

    # --- Phases 1 to 3: Detailed Demonstration on Sample Dataset ---
    graph, parcels, vehicle_capacity = build_demo_dataset()
    planner = CourierPlanner(graph=graph, depot_id="D0")
    packing_plan, route_plan = planner.plan(
        parcels=parcels,
        vehicle_capacity=vehicle_capacity,
        keep_dp_table=True,
    )

    demo_report = format_execution_report(parcels, graph, packing_plan, route_plan)
    print(demo_report)

    trace_path = os.path.join(outputs_dir, "demo_trace.txt")
    with open(trace_path, "w", encoding="utf-8") as fh:
        fh.write(demo_report + "\n")

    route_img_path = os.path.join(outputs_dir, "route_visualization.png")
    plot_demo_route(graph, packing_plan, route_plan, route_img_path)

    # --- Phase 4: Multi-Scale Performance Benchmarking ---
    print("\nRunning Phase 4 scaling benchmarks...")
    results = run_benchmarks(outputs_dir)
    bench_table = format_benchmark_table(results)
    print(bench_table)

    with open(trace_path, "a", encoding="utf-8") as fh:
        fh.write("\n" + bench_table + "\n")

    print(f"\nGenerated artifacts in: {outputs_dir}")
    print(f"  - Execution trace : {trace_path}")
    print(f"  - Route map PNG   : {route_img_path}")
    print(f"  - Runtime chart   : {os.path.join(outputs_dir, 'runtime_chart.png')}")
    print(f"  - Benchmark CSV   : {os.path.join(outputs_dir, 'benchmark_results.csv')}")


if __name__ == "__main__":
    main()
