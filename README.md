# Intelligent Courier Planning System (Capstone Project)

**Author:** Sneha Kumari  
**Roll No.:** 2501060163  

An end-to-end Python prototype that simulates an intelligent courier planning system by combining **sorting**, **dynamic programming**, **graph shortest-path algorithms**, and **route approximation**.

---

## Project Structure

```text
courier_capstone/
├── main.py                      # Main runner: executes Phases 1-3 demo & Phase 4 benchmarks
├── src/
│   ├── __init__.py
│   ├── models.py                # Data models (DeliveryPoint, Parcel, PackingPlan, RoutePlan)
│   ├── sorting.py               # Phase 2A: Custom Merge Sort (priority DESC, deadline ASC)
│   ├── knapsack.py              # Phase 2B: 0/1 Knapsack Dynamic Programming + DP table formatter
│   ├── graph.py                 # Phase 3A: Adjacency-list DeliveryGraph & Dijkstra's Algorithm
│   ├── routing.py               # Phase 3B: All-pairs Dijkstra matrix & Nearest-Neighbor TSP
│   ├── planner.py               # Integrated CourierPlanner pipeline & formatted trace builder
│   ├── dataset.py               # Deterministic demo scenario + synthetic multi-size generator
│   └── benchmark.py             # Phase 4: Scaling experiments, CSV export & Matplotlib charts
├── tests/
│   └── test_courier_system.py   # Unit & integration tests (unittest)
├── docs/
│   ├── PHASE1_DESIGN.md         # Phase 1: Problem design, data structures & algorithm selection
│   └── FINAL_REPORT.md          # Phase 5: Complete Capstone report with traces & analysis
└── outputs/                     # Generated traces, benchmark CSV, and PNG visualizations
    ├── demo_trace.txt
    ├── benchmark_results.csv
    ├── route_visualization.png
    └── runtime_chart.png
```

---

## How to Run

### 1. Run the Complete Demo & Benchmarks
```bash
python main.py
```
This prints the full Phase 1–3 execution trace (sorted parcels, 0/1 Knapsack DP table, selected parcels, Dijkstra shortest paths from depot, and Nearest-Neighbor TSP route) followed by the Phase 4 multi-size benchmark table, and saves all outputs into `outputs/`.

### 2. Run the Unit & Integration Tests
```bash
python -m unittest discover -s tests -v
```

---

## Algorithms Implemented

| Step | Algorithm | Purpose | Time Complexity |
| :--- | :--- | :--- | :--- |
| Prioritization | **Merge Sort** | Sorts parcels by Priority (desc) then Deadline (asc) | $O(N \log N)$ |
| Box Filling | **0/1 Knapsack DP** | Selects max-value parcel subset within vehicle weight capacity $W$ | $O(N \cdot W)$ |
| Shortest Paths | **Dijkstra's Algorithm** | Computes shortest road paths across sparse city graph | $O((V + E) \log V)$ per stop |
| Route Tour | **Nearest-Neighbor TSP** | Approximates shortest closed tour visiting all packed stops | $O(K^2)$ for $K$ stops |
