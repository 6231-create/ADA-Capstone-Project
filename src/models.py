"""Data models for the Intelligent Courier Planning System (Phase 1)."""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class DeliveryPoint:
    """Represents a physical location (depot or customer stop) in the road network."""

    node_id: str
    name: str
    x: float = 0.0
    y: float = 0.0


@dataclass(frozen=True)
class Parcel:
    """Represents a parcel to be prioritized, packed, and delivered."""

    parcel_id: str
    destination_id: str
    weight: int          # Integer weight (kg) so 0/1 Knapsack DP table uses exact indices
    value: int           # Utility/priority score gained by delivering this parcel
    deadline: int        # Delivery deadline in hours from dispatch (lower = more urgent)
    priority: int        # Priority tier (higher = more important, e.g. 1=Low .. 5=Express)
    description: str = ""


@dataclass
class PackingPlan:
    """Result of Phase 2: sorted parcels, DP table evidence, and chosen parcels."""

    capacity: int
    sorted_parcels: List[Parcel]
    selected_parcels: List[Parcel]
    total_weight: int
    total_value: int
    dp_table: List[List[int]] = field(default_factory=list)


@dataclass
class RoutePlan:
    """Result of Phase 3: shortest paths, ordered stop sequence, and total distance."""

    depot_id: str
    stops_to_visit: List[str]
    ordered_route: List[str]
    leg_details: List[Dict[str, object]]
    total_distance: float
    shortest_paths_from_depot: Dict[str, Dict[str, object]]
