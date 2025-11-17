"""
NetworkGraph class for representing network topology.
Implements graph data structure using adjacency list.
"""

from typing import Dict, List, Set, Optional, Any
import json


class Node:
    """Represents a node in the network (router or computer)."""
    
    def __init__(self, node_id: str, node_type: str, label: str = "", role: str = "none"):
        """
        Initialize a network node.
        
        Args:
            node_id: Unique identifier for the node
            node_type: Type of node ('router' or 'computer')
            label: Display name for the node
            role: Role of the node ('source', 'destination', or 'none')
        """
        self.id = node_id
        self.type = node_type
        self.label = label or node_id
        self.role = role
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary representation."""
        return {
            'id': self.id,
            'type': self.type,
            'label': self.label,
            'role': self.role
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Node':
        """Create node from dictionary representation."""
        return Node(
            node_id=data['id'],
            node_type=data['type'],
            label=data.get('label', data['id']),
            role=data.get('role', 'none')
        )


class Edge:
    """Represents an edge (connection) between two nodes."""
    
    def __init__(self, source: str, target: str, weight: float = 1.0):
        """
        Initialize an edge.
        
        Args:
            source: Source node ID
            target: Target node ID
            weight: Edge weight/cost (default 1.0)
        """
        self.source = source
        self.target = target
        self.weight = weight
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert edge to dictionary representation."""
        return {
            'source': self.source,
            'target': self.target,
            'weight': self.weight
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Edge':
        """Create edge from dictionary representation."""
        return Edge(
            source=data['source'],
            target=data['target'],
            weight=data.get('weight', 1.0)
        )


class NetworkGraph:
    """
    Graph representation of network topology using adjacency list.
    Supports bidirectional edges for network routing.
    """
    
    def __init__(self):
        """Initialize an empty network graph."""
        self.nodes: Dict[str, Node] = {}
        self.adjacency_list: Dict[str, Set[str]] = {}
        self.edges: Dict[tuple, float] = {}  # (source, target) -> weight
    
    def add_node(self, node_id: str, node_type: str, label: str = "", role: str = "none") -> Node:
        """
        Add a node to the graph.
        
        Args:
            node_id: Unique identifier for the node
            node_type: Type of node ('router' or 'computer')
            label: Display name for the node
            role: Role of the node ('source', 'destination', or 'none')
        
        Returns:
            The created Node object
        """
        if node_id in self.nodes:
            raise ValueError(f"Node {node_id} already exists")
        
        node = Node(node_id, node_type, label, role)
        self.nodes[node_id] = node
        self.adjacency_list[node_id] = set()
        return node

    def remove_node(self, node_id: str) -> None:
        """
        Remove a node and all its connections from the graph.
        
        Args:
            node_id: ID of the node to remove
        """
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} does not exist")
        
        # Remove all edges connected to this node
        neighbors = list(self.adjacency_list[node_id])
        for neighbor in neighbors:
            self.remove_edge(node_id, neighbor)
        
        # Remove edges where this node is the target
        for other_node in list(self.adjacency_list.keys()):
            if node_id in self.adjacency_list[other_node]:
                self.remove_edge(other_node, node_id)
        
        # Remove the node itself
        del self.nodes[node_id]
        del self.adjacency_list[node_id]
    
    def add_edge(self, source: str, target: str, weight: float = 1.0, bidirectional: bool = True) -> None:
        """
        Add an edge between two nodes.
        
        Args:
            source: Source node ID
            target: Target node ID
            weight: Edge weight/cost (default 1.0)
            bidirectional: If True, create edge in both directions (default True)
        """
        if source not in self.nodes:
            raise ValueError(f"Source node {source} does not exist")
        if target not in self.nodes:
            raise ValueError(f"Target node {target} does not exist")
        
        # Add edge from source to target
        self.adjacency_list[source].add(target)
        self.edges[(source, target)] = weight
        
        # Add reverse edge if bidirectional
        if bidirectional:
            self.adjacency_list[target].add(source)
            self.edges[(target, source)] = weight
    
    def remove_edge(self, source: str, target: str, bidirectional: bool = True) -> None:
        """
        Remove an edge between two nodes.
        
        Args:
            source: Source node ID
            target: Target node ID
            bidirectional: If True, remove edge in both directions (default True)
        """
        if source not in self.nodes or target not in self.nodes:
            return
        
        # Remove edge from source to target
        if target in self.adjacency_list[source]:
            self.adjacency_list[source].remove(target)
        if (source, target) in self.edges:
            del self.edges[(source, target)]
        
        # Remove reverse edge if bidirectional
        if bidirectional:
            if source in self.adjacency_list[target]:
                self.adjacency_list[target].remove(source)
            if (target, source) in self.edges:
                del self.edges[(target, source)]
    
    def get_neighbors(self, node_id: str) -> List[str]:
        """
        Get all neighbors of a node.
        
        Args:
            node_id: ID of the node
        
        Returns:
            List of neighbor node IDs
        """
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} does not exist")
        
        return list(self.adjacency_list[node_id])
    
    def get_edge_weight(self, source: str, target: str) -> Optional[float]:
        """
        Get the weight of an edge.
        
        Args:
            source: Source node ID
            target: Target node ID
        
        Returns:
            Edge weight or None if edge doesn't exist
        """
        return self.edges.get((source, target))
    
    def node_exists(self, node_id: str) -> bool:
        """Check if a node exists in the graph."""
        return node_id in self.nodes
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Get a node by ID."""
        return self.nodes.get(node_id)
    
    def get_all_nodes(self) -> List[Node]:
        """Get all nodes in the graph."""
        return list(self.nodes.values())
    
    def get_all_edges(self) -> List[Edge]:
        """Get all edges in the graph."""
        edges = []
        seen = set()
        for (source, target), weight in self.edges.items():
            # For bidirectional edges, only include one direction
            edge_key = tuple(sorted([source, target]))
            if edge_key not in seen:
                edges.append(Edge(source, target, weight))
                seen.add(edge_key)
        return edges
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert graph to dictionary representation for JSON serialization.
        
        Returns:
            Dictionary with 'nodes' and 'edges' keys
        """
        return {
            'nodes': [node.to_dict() for node in self.nodes.values()],
            'edges': [edge.to_dict() for edge in self.get_all_edges()]
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'NetworkGraph':
        """
        Create graph from dictionary representation.
        
        Args:
            data: Dictionary with 'nodes' and 'edges' keys
        
        Returns:
            NetworkGraph instance
        """
        graph = NetworkGraph()
        
        # Add all nodes
        for node_data in data.get('nodes', []):
            node = Node.from_dict(node_data)
            graph.nodes[node.id] = node
            graph.adjacency_list[node.id] = set()
        
        # Add all edges
        for edge_data in data.get('edges', []):
            edge = Edge.from_dict(edge_data)
            graph.add_edge(edge.source, edge.target, edge.weight, bidirectional=True)
        
        return graph
    
    def to_json(self) -> str:
        """Convert graph to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    @staticmethod
    def from_json(json_str: str) -> 'NetworkGraph':
        """Create graph from JSON string."""
        data = json.loads(json_str)
        return NetworkGraph.from_dict(data)
    
    def __len__(self) -> int:
        """Return the number of nodes in the graph."""
        return len(self.nodes)
    
    def __repr__(self) -> str:
        """String representation of the graph."""
        return f"NetworkGraph(nodes={len(self.nodes)}, edges={len(self.edges)//2})"
