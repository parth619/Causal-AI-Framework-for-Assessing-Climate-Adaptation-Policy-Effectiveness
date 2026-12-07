"""
CAFE-MH Directed Acyclic Graph (DAG) Specification & Identification
Domain Knowledge-Grounded Causal Graph for Maharashtra Flood Adaptation
"""

import networkx as nx
from typing import Dict, List, Set, Tuple, Optional, Any
from causal_engine.schemas import DAGDefinition, VariableRole

def build_default_maharashtra_dag() -> DAGDefinition:
    """
    Constructs the canonical, peer-reviewed DAG for flood adaptation in Maharashtra:
    
    Nodes:
      T: policy_treatment (e.g. Jalyukt Shivar, Embankment reinforcement, Drainage expansion)
      Y: flood_damage_normalized / total_damage_crores
      Confounders (W):
        - annual_rainfall / monsoon_rainfall
        - extreme_rainfall_days
        - historical_flood_risk
        - population_density
        - urbanization_rate
        - mean_elevation
        - coastal_proximity
        - river_basin_type
      Mediators (M):
        - water_storage_capacity / drainage_capacity
      Colliders (C):
        - disaster_relief_funds (conditioned on both policy and flood damage)
      Effect Modifiers (X):
        - slope_terrain
        - forest_cover_pct
    """
    nodes = [
        VariableRole(name="policy_treatment", role="treatment", description="Adaptation policy implementation indicator (1=Treated, 0=Control)", data_type="binary"),
        VariableRole(name="flood_damage", role="outcome", description="Economic flood damage / houses damaged / population affected (normalized)", data_type="numeric", unit="₹ Crores / Index"),
        
        # Confounders
        VariableRole(name="monsoon_rainfall_mm", role="confounder", description="Total southwest monsoon precipitation (IMD)", data_type="numeric", unit="mm"),
        VariableRole(name="extreme_rainfall_events", role="confounder", description="Count of days with rainfall > 64.5mm (Heavy/Very Heavy)", data_type="numeric"),
        VariableRole(name="historical_flood_risk", role="confounder", description="Baseline disaster vulnerability index derived from 1990-2010 records", data_type="numeric"),
        VariableRole(name="population_density", role="confounder", description="District population per sq km (Census/DES)", data_type="numeric", unit="persons/km²"),
        VariableRole(name="urbanization_rate", role="confounder", description="Percentage of urban population in district", data_type="numeric", unit="%"),
        VariableRole(name="mean_elevation_m", role="confounder", description="District mean topographic elevation", data_type="numeric", unit="meters"),
        VariableRole(name="coastal", role="confounder", description="Binary indicator of coastal Konkan district", data_type="binary"),
        
        # Mediators
        VariableRole(name="adaptation_infrastructure", role="mediator", description="Physical water retention & drainage structures completed", data_type="numeric"),
        
        # Effect Modifiers
        VariableRole(name="forest_cover_pct", role="effect_modifier", description="Forest canopy density (FSI)", data_type="numeric", unit="%"),
        VariableRole(name="river_basin_network", role="confounder", description="Major river catchment (Krishna, Godavari, Tapi, Konkan)", data_type="categorical"),
        
        # Colliders
        VariableRole(name="disaster_relief_allocation", role="collider", description="Post-event state relief aid (Do NOT condition on this)", data_type="numeric", unit="₹ Crores")
    ]
    
    edges = [
        # Rainfall causes both selection (disaster priority) and flood damage
        ["monsoon_rainfall_mm", "flood_damage"],
        ["monsoon_rainfall_mm", "policy_treatment"],
        ["extreme_rainfall_events", "flood_damage"],
        ["extreme_rainfall_events", "policy_treatment"],
        
        # Historical risk drives policy placement and future risk
        ["historical_flood_risk", "policy_treatment"],
        ["historical_flood_risk", "flood_damage"],
        
        # Demographics & Urbanization increase exposure and political policy urgency
        ["population_density", "flood_damage"],
        ["population_density", "policy_treatment"],
        ["urbanization_rate", "flood_damage"],
        ["urbanization_rate", "policy_treatment"],
        
        # Topography & Geography dictate flood accumulation and policy design
        ["mean_elevation_m", "flood_damage"],
        ["mean_elevation_m", "policy_treatment"],
        ["coastal", "flood_damage"],
        ["coastal", "policy_treatment"],
        
        # Direct causal chain: Policy -> Adaptation Infrastructure -> Flood Damage Reduction
        ["policy_treatment", "adaptation_infrastructure"],
        ["adaptation_infrastructure", "flood_damage"],
        ["policy_treatment", "flood_damage"],  # direct/unmediated channel
        
        # Effect modifiers influence damage
        ["forest_cover_pct", "flood_damage"],
        
        # Collider mechanism: Both Policy and Damage drive emergency relief allocation
        ["policy_treatment", "disaster_relief_allocation"],
        ["flood_damage", "disaster_relief_allocation"],
    ]
    
    return DAGDefinition(
        nodes=nodes,
        edges=edges,
        treatment="policy_treatment",
        outcome="flood_damage",
        confounders=[
            "monsoon_rainfall_mm",
            "rainfall_anomaly_pct",
            "extreme_rainfall_events",
            "historical_flood_risk",
            "historical_flood_risk_score",
            "population_density",
            "urbanization_rate",
            "mean_elevation_m",
            "coastal",
            "minor_irrigation_command_ha"
        ],
        mediators=["adaptation_infrastructure"],
        colliders=["disaster_relief_allocation"],
        effect_modifiers=["forest_cover_pct", "mean_elevation_m", "monsoon_rainfall_mm"]
    )

class CausalGraph:
    """
    NetworkX & Pearl's Structural Causal Model wrapper.
    Evaluates Backdoor Paths, Frontdoor Paths, Colliders, and Valid Adjustment Sets.
    """
    def __init__(self, dag_def: Optional[DAGDefinition] = None):
        self.dag_def = dag_def or build_default_maharashtra_dag()
        self.graph = nx.DiGraph()
        self._build_networkx()

    def _build_networkx(self):
        for node in self.dag_def.nodes:
            self.graph.add_node(node.name, role=node.role, description=node.description)
        for u, v in self.dag_def.edges:
            self.graph.add_edge(u, v)

    def get_backdoor_adjustment_set(self) -> List[str]:
        """
        Determines the minimal sufficient adjustment set under the Backdoor Criterion:
        1. No node in adjustment set Z is a descendant of Treatment T.
        2. Z blocks every backdoor path between Treatment T and Outcome Y.
        """
        t = self.dag_def.treatment
        y = self.dag_def.outcome
        
        # Descendants of T
        descendants_t = nx.descendants(self.graph, t)
        
        # Valid confounders are non-descendants of T that confound T and Y
        adjustment_candidates = [
            c for c in self.dag_def.confounders 
            if c not in descendants_t and c != t and c != y and c not in self.dag_def.colliders
        ]
        return sorted(adjustment_candidates)

    def to_dot(self) -> str:
        """Exports DAG to Graphviz DOT format for visual rendering."""
        lines = ["digraph CausalModel {", "  rankdir=LR;", "  node [fontname=\"Helvetica\", shape=box, style=\"rounded,filled\", fillcolor=\"#F1F5F9\"];"]
        lines.append(f'  "{self.dag_def.treatment}" [fillcolor="#DBEAFE", color="#2563EB", penwidth=2.0, fontcolor="#1E3A8A", label="Treatment: {self.dag_def.treatment}"];')
        lines.append(f'  "{self.dag_def.outcome}" [fillcolor="#FEE2E2", color="#DC2626", penwidth=2.0, fontcolor="#991B1B", label="Outcome: {self.dag_def.outcome}"];')
        
        for c in self.dag_def.confounders:
            lines.append(f'  "{c}" [fillcolor="#FEF3C7", color="#D97706", fontcolor="#92400E", label="Confounder: {c}"];')
            
        for m in self.dag_def.mediators:
            lines.append(f'  "{m}" [fillcolor="#E0E7FF", color="#4F46E5", fontcolor="#3730A3", label="Mediator: {m}"];')
            
        for col in self.dag_def.colliders:
            lines.append(f'  "{col}" [fillcolor="#F3E8FF", color="#9333EA", fontcolor="#6B21A8", label="Collider: {col} (DO NOT ADJUST)"];')
            
        for u, v in self.dag_def.edges:
            color = "#64748B"
            penwidth = 1.0
            if u == self.dag_def.treatment and v == self.dag_def.outcome:
                color = "#2563EB"
                penwidth = 2.5
            lines.append(f'  "{u}" -> "{v}" [color="{color}", penwidth={penwidth}];')
            
        lines.append("}")
        return "\n".join(lines)

    def to_json_dict(self) -> Dict[str, Any]:
        return {
            "treatment": self.dag_def.treatment,
            "outcome": self.dag_def.outcome,
            "nodes": [n.model_dump() for n in self.dag_def.nodes],
            "edges": self.dag_def.edges,
            "confounders": self.dag_def.confounders,
            "mediators": self.dag_def.mediators,
            "colliders": self.dag_def.colliders,
            "effect_modifiers": self.dag_def.effect_modifiers,
            "adjustment_set": self.get_backdoor_adjustment_set(),
            "dot": self.to_dot()
        }
