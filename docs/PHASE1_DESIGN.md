# Phase 1: Courier Problem Design and Planning

## 1. Problem Statement
An urban courier hub dispatches a single delivery vehicle with a fixed weight capacity $W$ from a central **Depot** (`D0`). Given a backlog of pending parcels—each having a weight, business value/utility, delivery deadline, and priority tier—and a road network connecting customer delivery points, the system must automatically determine:
1. **Which parcels to load** onto the delivery vehicle for the current trip (an **optimized packing plan**), and
2. **In what order to visit** the destination points and return to the depot (an **ordered delivery route**) to minimize total travel distance.

---

## 2. Data Design

### 2.1 Parcel Attributes (`Parcel`)
| Attribute | Type | Description | Role in Algorithms |
| :--- | :--- | :--- | :--- |
| `parcel_id` | `str` | Unique identifier (e.g., `P01`) | Tracking, output traces, tie-breaking |
| `destination_id` | `str` | Target delivery node ID (e.g., `C3`) | Maps packed parcels to graph stops |
| `weight` | `int` | Weight in kilograms ($w_i > 0$) | Constraint in 0/1 Knapsack DP |
| `value` | `int` | Delivery utility / profit score ($v_i > 0$) | Objective maximized in 0/1 Knapsack DP |
| `deadline` | `int` | Hours until due ($d_i > 0$, smaller = more urgent) | Secondary sort key (Earliest Deadline First) |
| `priority` | `int` | Service tier ($1$ = Standard to $5$ = Express) | Primary sort key (Highest Priority First) |
| `description` | `str` | Short item label | Human-readable packing manifest |

### 2.2 Delivery Points (`DeliveryPoint`)
Each vertex in the road network represents either the **Depot** (`D0`) or a **Customer Delivery Point** (`C1`, `C2`, ...):
- `node_id`: Unique node identifier (`"D0"`, `"C1"`, ...)
- `name`: Human-readable location name (e.g., `"Central Depot"`, `"Tech Park"`)
- `(x, y)`: 2D coordinates (used for visualization and synthetic benchmark graph generation)

### 2.3 Graph Format (`DeliveryGraph`)
- **Representation:** Weighted, undirected **adjacency list** (`dict[str, list[tuple[str, float]]]`).
  - Why adjacency list? Real road networks are sparse ($E \approx O(V)$ rather than $V^2$). An adjacency list uses $O(V + E)$ space and lets Dijkstra's algorithm iterate only over existing road segments incident to each node.
- **Edge weights:** Non-negative road distances in kilometers ($w(u, v) \ge 0$), satisfying Dijkstra's requirement.

---

## 3. Algorithm Selection and Integration

| Phase / Step | Selected Algorithm | Time Complexity | Space Complexity | Why Selected? |
| :--- | :--- | :--- | :--- | :--- |
| **Step 1: Parcel Prioritization** | **Merge Sort** | $O(N \log N)$ worst, avg, best | $O(N)$ | Guaranteed $O(N \log N)$ worst-case performance (unlike Quick Sort's $O(N^2)$ worst case) and **stability**, preserving original arrival order when priority and deadline tie. |
| **Step 2: Box / Vehicle Filling** | **0/1 Knapsack (Dynamic Programming)** | $O(N \cdot W)$ | $O(N \cdot W)$ | Parcels cannot be split (0/1 constraint). Bottom-up DP guarantees the **exact optimal** subset maximizing value within capacity $W$, and produces a traceable DP table for verification. |
| **Step 3: Shortest Paths** | **Dijkstra's Algorithm (Binary Min-Heap)** | $O((V + E) \log V)$ per source | $O(V + E)$ | Non-negative road distances allow Dijkstra to compute exact shortest paths between the depot and all required customer stops efficiently. |
| **Step 4: Delivery Route** | **Nearest-Neighbor TSP Approximation** | $O(K^2)$ for $K$ stops | $O(K^2)$ | Exact TSP is NP-hard ($O(K!)$ or $O(K^2 2^K)$). Nearest-Neighbor runs in polynomial time, greedily picking the closest unvisited stop via the Dijkstra distance matrix and returning to the depot. |

---

## 4. End-to-End Architecture & Data Flow

```text
  [Raw Parcel List] ──▶ (1) Merge Sort ──▶ [Sorted Parcels: Priority ↓, Deadline ↑]
                                                    │
                                                    ▼
  [Vehicle Capacity W] ──────────────▶ (2) 0/1 Knapsack DP ──▶ [Optimized Packing Plan]
                                                                        │
                                             Extract unique destinations │
                                                                        ▼
  [Customer Road Graph] ─────────────▶ (3) Dijkstra's Algorithm ──▶ [All-Pairs Distance Matrix]
                                                                        │
                                                                        ▼
                                       (4) Nearest-Neighbor TSP ──▶ [Ordered Delivery Route + Depot Return]
```

### How the Four Algorithms Work Together
1. **Merge Sort** orders the incoming parcels by highest priority first, breaking ties by earliest deadline (and smallest weight / ID), making the packing order deterministic and transparent.
2. **0/1 Knapsack DP** operates on the sorted parcel list and vehicle capacity $W$ to pick the exact subset of parcels with maximum total value without exceeding $W$. (When multiple subsets achieve the same optimal value, processing higher-priority parcels earlier allows clean tie-breaking.)
3. **Destination Extraction** collects the unique `destination_id` values from the packed parcels (plus the depot `D0`). Stops with no packed parcels are skipped, avoiding wasted travel.
4. **Dijkstra's Algorithm** runs from the depot and each required stop to build exact shortest-path distances and road-level paths across the customer road graph.
5. **Nearest-Neighbor TSP** uses those Dijkstra shortest-path distances to sequence the stops into an efficient closed tour starting and ending at `D0`, expanding each leg into the actual turn-by-turn road nodes.
