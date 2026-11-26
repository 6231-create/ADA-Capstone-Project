# Intelligent Courier Planning System — Final Capstone Report

**Student Name:** Sneha Kumari  
**Roll No.:** 2501060163  


## 1. Executive Summary
This prototype implements an **Intelligent Courier Planning System** in Python that automates two core logistics decisions for a single delivery vehicle of capacity $W = 20\text{ kg}$ departing from a central depot (`D0`):
1. **Optimal Packing Plan:** Prioritizing incoming parcels with **Merge Sort** and selecting the highest-value feasible load via **0/1 Knapsack Dynamic Programming**.
2. **Ordered Delivery Route:** Computing exact road distances with **Dijkstra's Algorithm** and sequencing stops with **Nearest-Neighbor TSP Approximation**.

On the 8-node, 10-parcel demonstration dataset, the system packs **5 parcels** filling **20 / 20 kg** with maximum total utility **189**, and produces a closed tour **`D0 -> C5 -> C1 -> C7 -> C2 -> D0`** of total length **18.8 km**.

---

## 2. Phase 1: Problem Design & Architecture
*(Full architectural breakdown is also available in [PHASE1_DESIGN.md](PHASE1_DESIGN.md).)*

- **Parcel Model (`Parcel`):** `parcel_id`, `destination_id`, `weight` (kg), `value` (utility score), `deadline` (hours), `priority` (tier 1–5), `description`.
- **Delivery Network (`DeliveryGraph`):** Sparse undirected weighted adjacency list storing 8 locations (`D0` Central Depot and `C1`–`C7` customer stops) and 13 road segments.
- **Integration Pipeline (`CourierPlanner`):**
  1. `merge_sort_parcels` orders parcels by `(-priority, deadline, weight, parcel_id)`.
  2. `knapsack_packing_plan` computes the $(N+1) \times (W+1)$ DP table and backtracks to select optimal parcels.
  3. Unique destination IDs of selected parcels are extracted (skipping `C3`, `C4`, `C6` which have no packed parcels).
  4. `compute_shortest_path_matrix` runs Dijkstra from `D0` and each required stop.
  5. `build_nearest_neighbor_route` builds the greedy nearest-neighbor tour and expands each leg to road-level hops.

---

## 3. Phase 2: Package Prioritization & Box Filling

### 3.1 Merge Sort Output (Priority DESC, Deadline ASC)
| Rank | ID | Dest | Weight (kg) | Value | Priority | Deadline (h) | Description |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `P01` | `C7` | 4 | 45 | 5 | 2 | Lab Diagnostics Kit |
| 2 | `P02` | `C2` | 6 | 50 | 5 | 3 | Server Rack Module |
| 3 | `P10` | `C5` | 4 | 36 | 4 | 3 | Pharmacy Order |
| 4 | `P05` | `C4` | 5 | 40 | 4 | 3 | Microscope Optics |
| 5 | `P03` | `C1` | 3 | 30 | 4 | 4 | Legal Contracts |
| 6 | `P08` | `C2` | 3 | 28 | 4 | 4 | Network Switch |
| 7 | `P06` | `C5` | 2 | 22 | 3 | 5 | Bakery Supplies |
| 8 | `P04` | `C3` | 8 | 55 | 3 | 6 | Industrial Valves |
| 9 | `P09` | `C1` | 5 | 32 | 2 | 7 | Office Stationery |
| 10 | `P07` | `C6` | 7 | 48 | 2 | 8 | Home Appliance |

### 3.2 0/1 Knapsack DP Table & Selected Packing Plan
The full $11 \times 21$ DP table is recorded in `outputs/demo_trace.txt`. Key boundary values:
- After item 1 (`P01`, w=4, v=45): `dp[1][4..20] = 45`
- After item 2 (`P02`, w=6, v=50): `dp[2][10..20] = 95`
- After item 3 (`P10`, w=4, v=36): `dp[3][14..20] = 131`
- After item 6 (`P08`, w=3, v=28): `dp[6][20] = 189` (combining `P01 + P02 + P10 + P03 + P08`)
- Items 7–10 cannot improve capacity 20 beyond **189**.

**Selected Parcels (5 items, Total Weight = 20/20 kg, Total Value = 189):**
- `P01` -> `C7` (4 kg, val=45, Priority 5, Deadline 2h)
- `P02` -> `C2` (6 kg, val=50, Priority 5, Deadline 3h)
- `P10` -> `C5` (4 kg, val=36, Priority 4, Deadline 3h)
- `P03` -> `C1` (3 kg, val=30, Priority 4, Deadline 4h)
- `P08` -> `C2` (3 kg, val=28, Priority 4, Deadline 4h)

**Deferred Parcels (Next Trip):** `P05`, `P06`, `P04`, `P09`, `P07`.

---

## 4. Phase 3: Route Maker & Graph Processing

### 4.1 Dijkstra's Shortest Paths from Depot (`D0`)
| Destination | Shortest Distance | Road Path |
| :--- | :---: | :--- |
| `C1` (Downtown Plaza) | 3.2 km | `D0 -> C1` |
| `C2` (Tech Park) | 4.0 km | `D0 -> C2` |
| `C3` (Harbor Warehouse) | 7.5 km | `D0 -> C5 -> C3` |
| `C4` (University Campus) | 3.6 km | `D0 -> C4` |
| `C5` (Midtown Market) | 3.1 km | `D0 -> C5` |
| `C6` (Suburban Heights) | 6.5 km | `D0 -> C5 -> C6` |
| `C7` (Medical District) | 5.3 km | `D0 -> C1 -> C7` |

### 4.2 Nearest-Neighbor TSP Tour Construction
Required delivery stops: `{C1, C2, C5, C7}`
1. From `D0`: closest stop is **`C5`** (3.1 km).
2. From `C5`: shortest distances to `{C1, C2, C7}` are `C1` = 6.3 km (via `D0`), `C2` = 7.5 km (via `D0`), `C7` = 8.4 km. Nearest is **`C1`** (6.3 km).
3. From `C1`: closest of `{C2, C7}` is **`C7`** (2.1 km).
4. From `C7`: remaining stop is **`C2`** (3.3 km).
5. Return from `C2` to **`D0`** (4.0 km).

**Final Route Sequence:** `D0 -> C5 -> C1 -> C7 -> C2 -> D0`  
**Total Route Length:** $3.1 + 6.3 + 2.1 + 3.3 + 4.0 = \mathbf{18.8\text{ km}}$

![Planned Delivery Route](../outputs/route_visualization.png)

---

## 5. Phase 4: Performance Testing & Optimization

### 5.1 Observed Multi-Scale Benchmark Results
*(Recorded via `src/benchmark.py` and saved in `outputs/benchmark_results.csv`.)*

| Dataset | Stops ($K$) | Merge Sort (ms) | 0/1 Knapsack DP (ms) | Dijkstra (ms) | NN-TSP (ms) | Total (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Tiny ($N=20, V=10, W=30$) | 8 | 0.084 | 0.142 | 0.228 | 0.080 | 0.535 |
| Small ($N=100, V=30, W=100$) | 19 | 0.403 | 1.621 | 1.329 | 0.167 | 3.521 |
| Medium ($N=500, V=100, W=300$) | 67 | 2.384 | 24.656 | 16.380 | 0.932 | 44.353 |
| Large ($N=1500, V=250, W=600$) | 170 | 7.813 | 142.959 | 86.292 | 4.044 | 241.107 |
| XLarge ($N=3000, V=500, W=1000$) | 315 | 14.795 | 405.683 | 309.611 | 17.007 | 747.096 |

![Runtime Scaling Chart](../outputs/runtime_chart.png)

### 5.2 Analysis & Bottlenecks
- **0/1 Knapsack DP ($O(N \cdot W)$)** is the single largest cost at large scales (~54% of total time at $N=3000, W=1000$), growing bilinearly as both $N$ and $W$ increase.
- **Dijkstra All-Stops ($O(K(V + E)\log V)$)** is the second largest step (~41% at $V=500, K=315$), since Dijkstra runs once per unique delivery stop.
- **Merge Sort ($O(N \log N)$)** and **Nearest-Neighbor TSP ($O(K^2)$)** stay lightweight (~2.0% and ~2.3% respectively at 3,000 parcels and 315 stops).

### 5.3 Future Optimization Recommendations
1. **Route Improvement (2-Opt Local Search):** Nearest-Neighbor TSP can produce suboptimal crossovers (for example, `D0 -> C1 -> C7 -> C2 -> C5 -> D0` on the demo graph is $3.2 + 2.1 + 3.3 + 7.5 + 3.1 = 19.2\text{ km}$, whereas `D0 -> C5 -> C1 -> C7 -> C2 -> D0` is $18.8\text{ km}$, and `D0 -> C2 -> C7 -> C1 -> C5 -> D0` is also $18.8\text{ km}$). Adding a $O(K^2)$ **2-opt** pass can further shorten larger tours.
2. **Space/Cache Optimization in Knapsack:** Using a 1D rolling DP array (`keep_dp_table=False`) reduces memory from $O(N \cdot W)$ to $O(W)$ when the full table is not needed for auditing, or scaling weights by GCD (e.g., dividing weights by 10 if all weights are multiples of 10).
3. **Multi-Trip & Deadline-Aware Routing:** Currently, deadlines influence sorting and tie-breaking, while TSP optimizes distance. Extending TSP to **VRPTW (Vehicle Routing with Time Windows)** or **multi-trip scheduling** for deferred parcels would prevent late deliveries on large backlogs.
4. **Graph Preprocessing (A* / Contraction Hierarchies):** For city-scale road graphs ($V > 10{,}000$), replacing plain Dijkstra with **A\*** (using Euclidean coordinates `(x, y)` already stored on `DeliveryPoint`) or **Contraction Hierarchies** would sharply reduce shortest-path query times.

---

## 6. Verification & Correctness Evidence
All 7 unit and integration tests in `tests/test_courier_system.py` pass (`python -m unittest discover -s tests -v`), verifying:
- Merge Sort multi-key ordering & edge cases (empty/single parcel lists)
- 0/1 Knapsack exact optimality against a greedy-ratio trap and equivalence of compact DP
- Dijkstra multi-hop shortest path correctness
- Nearest-Neighbor TSP stop coverage, depot return, and end-to-end synthetic dataset execution.
