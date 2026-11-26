"""Unit and integration tests for the Intelligent Courier Planning System."""

import unittest

from src.dataset import build_demo_dataset, generate_synthetic_dataset
from src.graph import DeliveryGraph
from src.knapsack import knapsack_packing_plan
from src.models import DeliveryPoint, Parcel
from src.planner import CourierPlanner
from src.routing import nearest_neighbor_tsp
from src.sorting import merge_sort_parcels


class TestSorting(unittest.TestCase):
    def test_merge_sort_priority_desc_then_deadline_asc(self) -> None:
        parcels = [
            Parcel("P1", "C1", weight=3, value=20, deadline=5, priority=2),
            Parcel("P2", "C2", weight=4, value=40, deadline=4, priority=5),
            Parcel("P3", "C3", weight=2, value=35, deadline=2, priority=5),
            Parcel("P4", "C1", weight=5, value=30, deadline=1, priority=3),
        ]
        sorted_list = merge_sort_parcels(parcels)
        self.assertEqual([p.parcel_id for p in sorted_list], ["P3", "P2", "P4", "P1"])

    def test_merge_sort_empty_and_single(self) -> None:
        self.assertEqual(merge_sort_parcels([]), [])
        single = [Parcel("P1", "C1", weight=2, value=10, deadline=3, priority=1)]
        self.assertEqual(merge_sort_parcels(single), single)


class TestKnapsack(unittest.TestCase):
    def test_knapsack_optimal_selection_vs_greedy_trap(self) -> None:
        # Classic 0/1 Knapsack case where greedy value-per-weight picks suboptimal item
        parcels = [
            Parcel("A", "C1", weight=6, value=60, deadline=2, priority=5),   # ratio 10
            Parcel("B", "C2", weight=5, value=45, deadline=3, priority=4),   # ratio 9
            Parcel("C", "C3", weight=5, value=45, deadline=4, priority=4),   # ratio 9
        ]
        # Capacity 10: greedy picks A (60); optimal picks B + C (weight 10, value 90)
        plan = knapsack_packing_plan(parcels, capacity=10, keep_dp_table=True)
        self.assertEqual(plan.total_value, 90)
        self.assertEqual(plan.total_weight, 10)
        self.assertEqual({p.parcel_id for p in plan.selected_parcels}, {"B", "C"})
        self.assertEqual(len(plan.dp_table), 4)
        self.assertEqual(len(plan.dp_table[0]), 11)

    def test_knapsack_space_optimized_matches_full_table(self) -> None:
        _, parcels, capacity = build_demo_dataset()
        sorted_parcels = merge_sort_parcels(parcels)
        full_plan = knapsack_packing_plan(sorted_parcels, capacity, keep_dp_table=True)
        compact_plan = knapsack_packing_plan(sorted_parcels, capacity, keep_dp_table=False)
        self.assertEqual(full_plan.total_value, compact_plan.total_value)
        self.assertEqual(full_plan.total_weight, compact_plan.total_weight)
        self.assertLessEqual(full_plan.total_weight, capacity)


class TestGraphAndRouting(unittest.TestCase):
    def test_dijkstra_shortest_path_prefers_multi_hop_when_shorter(self) -> None:
        graph = DeliveryGraph()
        for nid in ["D0", "C1", "C2"]:
            graph.add_node(DeliveryPoint(nid, nid))
        graph.add_edge("D0", "C2", 10.0)
        graph.add_edge("D0", "C1", 2.0)
        graph.add_edge("C1", "C2", 3.0)

        dists, preds = graph.dijkstra("D0")
        self.assertAlmostEqual(dists["C2"], 5.0)
        self.assertEqual(DeliveryGraph.reconstruct_path(preds, "D0", "C2"), ["D0", "C1", "C2"])

    def test_nearest_neighbor_tsp_visits_all_stops_and_returns_to_depot(self) -> None:
        graph, parcels, cap = build_demo_dataset()
        planner = CourierPlanner(graph, depot_id="D0")
        packing_plan, route_plan = planner.plan(parcels, cap)

        required_stops = {p.destination_id for p in packing_plan.selected_parcels}
        self.assertEqual(route_plan.ordered_route[0], "D0")
        self.assertEqual(route_plan.ordered_route[-1], "D0")
        self.assertEqual(set(route_plan.ordered_route[1:-1]), required_stops)
        self.assertEqual(len(route_plan.ordered_route), len(required_stops) + 2)
        self.assertGreater(route_plan.total_distance, 0.0)

    def test_end_to_end_synthetic_dataset(self) -> None:
        graph, parcels, cap = generate_synthetic_dataset(num_nodes=20, num_parcels=40, vehicle_capacity=60, seed=7)
        planner = CourierPlanner(graph, depot_id="D0")
        packing_plan, route_plan = planner.plan(parcels, cap)
        self.assertLessEqual(packing_plan.total_weight, cap)
        self.assertEqual(route_plan.ordered_route[0], "D0")
        self.assertEqual(route_plan.ordered_route[-1], "D0")


if __name__ == "__main__":
    unittest.main()
