from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Parcel:
    """Represents a single parcel to be delivered."""

    parcel_id: str
    destination: str
    weight_kg: float
    priority: int  # 1 (low) to 5 (urgent)
    deadline_min: int  # delivery deadline in minutes from trip start
    value: float = 0.0  # computed utility score for knapsack

    @property
    def weight_units(self) -> int:
        """Convert weight to integer 0.5 kg units for DP table indexing."""
        return max(1, int(round(self.weight_kg * 2)))


@dataclass(frozen=True)
class Node:
    """A junction or delivery point on the road network."""

    node_id: str
    name: str
    x: float
    y: float
    is_depot: bool = False


@dataclass(frozen=True)
class Edge:
    """An undirected weighted road segment between two nodes."""

    source: str
    target: str
    distance_km: float


@dataclass
class TripPlan:
    """Final output of the courier planning pipeline."""

    dataset_name: str
    mode: str
    capacity_kg: float
    sorted_parcels: List[Parcel]
    selected_parcels: List[Parcel]
    deferred_parcels: List[Parcel]
    total_weight_kg: float
    total_value: float
    route_stops: List[str]  # ordered stop node IDs (excluding depot)
    full_path: List[str]  # node-by-node path including depot & intermediate junctions
    total_distance_km: float
    estimated_time_min: float
    late_parcels: List[str] = field(default_factory=list)
    dp_table_shape: Tuple[int, int] = (0, 0)
    timings_ms: Dict[str, float] = field(default_factory=dict)
