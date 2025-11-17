"""
Topology validation module for network routing.
Validates topology structure, connectivity, and node assignments.
"""

from typing import List, Dict, Any, Set, Optional, Tuple
from .network_graph import NetworkGraph


class ValidationError(Exception):
    """Custom exception for topology validation errors."""
    pass


class TopologyValidator:
    """
    Validates network topology for routing scenarios.
    
    Validates:
    - Source and destination nodes exist
    - Source is a computer node (not router)
    - Destinations are computer nodes
    - Graph connectivity (reachability)
    - Basic topology structure
    """
    
    def __init__(self, graph: NetworkGraph):
        """
        Initialize validator with a network graph.
        
        Args:
            graph: NetworkGraph instance to validate
        """
        self.graph = graph
    
    def validate_topology(
        self, 
        source: str, 
        destinations: List[str],
        check_connectivity: bool = True
    ) -> Dict[str, Any]:
        """
        Perform comprehensive topology validation.
        
        Args:
            source: Source node ID
            destinations: List of destination node IDs
            check_connectivity: Whether to check graph connectivity (default True)
        
        Returns:
            Dictionary with validation results:
            {
                'valid': bool,
                'errors': List[str],
                'warnings': List[str],
                'connectivity': Dict[str, Any]
            }
        
        Raises:
            ValidationError: If critical validation fails
        """
        errors = []
        warnings = []
        connectivity_info = {}
        
        try:
            # Basic structure validation
            self._validate_basic_structure(errors)
            
            # Node existence validation
            self._validate_node_existence(source, destinations, errors)
            
            # Node type validation
            self._validate_node_types(source, destinations, errors, warnings)
            
            # Connectivity validation
            if check_connectivity and not errors:  # Only check if no critical errors
                connectivity_info = self._validate_connectivity(source, destinations, warnings)
            
            # Check for duplicate destinations
            self._validate_destinations(destinations, errors, warnings)
            
        except Exception as e:
            errors.append(f"Validation failed with exception: {str(e)}")
        
        is_valid = len(errors) == 0
        
        return {
            'valid': is_valid,
            'errors': errors,
            'warnings': warnings,
            'connectivity': connectivity_info
        }
    
    def _validate_basic_structure(self, errors: List[str]) -> None:
        """Validate basic graph structure."""
        if len(self.graph.nodes) == 0:
            errors.append("Topology has no nodes")
            return
        
        if len(self.graph.nodes) == 1:
            errors.append("Topology must have at least 2 nodes for routing")
            return
        
        # Check for isolated nodes (nodes with no connections)
        isolated_nodes = []
        for node_id in self.graph.nodes:
            if len(self.graph.get_neighbors(node_id)) == 0:
                isolated_nodes.append(node_id)
        
        if isolated_nodes:
            errors.append(f"Isolated nodes found (no connections): {isolated_nodes}")
    
    def _validate_node_existence(
        self, 
        source: str, 
        destinations: List[str], 
        errors: List[str]
    ) -> None:
        """Validate that source and destination nodes exist."""
        if not source:
            errors.append("Source node not specified")
        elif not self.graph.node_exists(source):
            errors.append(f"Source node '{source}' does not exist in topology")
        
        if not destinations:
            errors.append("No destination nodes specified")
        else:
            for dest in destinations:
                if not self.graph.node_exists(dest):
                    errors.append(f"Destination node '{dest}' does not exist in topology")
    
    def _validate_node_types(
        self, 
        source: str, 
        destinations: List[str], 
        errors: List[str],
        warnings: List[str]
    ) -> None:
        """Validate that source and destinations are computer nodes."""
        # Validate source node type
        if source and self.graph.node_exists(source):
            source_node = self.graph.get_node(source)
            if source_node.type != 'computer':
                errors.append(f"Source node '{source}' must be a computer, not a {source_node.type}")
        
        # Validate destination node types
        for dest in destinations:
            if self.graph.node_exists(dest):
                dest_node = self.graph.get_node(dest)
                if dest_node.type != 'computer':
                    errors.append(f"Destination node '{dest}' must be a computer, not a {dest_node.type}")
        
        # Check if source and destination are the same
        if source in destinations:
            warnings.append(f"Source node '{source}' is also a destination (single-node routing)")
    
    def _validate_destinations(
        self, 
        destinations: List[str], 
        errors: List[str],
        warnings: List[str]
    ) -> None:
        """Validate destination list."""
        # Check for duplicate destinations
        unique_destinations = set(destinations)
        if len(unique_destinations) != len(destinations):
            duplicates = [dest for dest in destinations if destinations.count(dest) > 1]
            warnings.append(f"Duplicate destinations found: {list(set(duplicates))}")
        
        # Warn about large number of destinations
        if len(unique_destinations) > 10:
            warnings.append(f"Large number of destinations ({len(unique_destinations)}) may impact training performance")
    
    def _validate_connectivity(
        self, 
        source: str, 
        destinations: List[str], 
        warnings: List[str]
    ) -> Dict[str, Any]:
        """
        Validate graph connectivity using BFS.
        
        Returns:
            Dictionary with connectivity information
        """
        connectivity_info = {
            'reachable_destinations': [],
            'unreachable_destinations': [],
            'shortest_paths': {},
            'graph_connected': False
        }
        
        if not source or not self.graph.node_exists(source):
            return connectivity_info
        
        # Find all reachable nodes from source using BFS
        reachable_nodes = self._bfs_reachable(source)
        connectivity_info['reachable_nodes_count'] = len(reachable_nodes)
        connectivity_info['total_nodes_count'] = len(self.graph.nodes)
        connectivity_info['graph_connected'] = len(reachable_nodes) == len(self.graph.nodes)
        
        # Check reachability of each destination
        for dest in destinations:
            if not self.graph.node_exists(dest):
                continue
                
            if dest in reachable_nodes:
                connectivity_info['reachable_destinations'].append(dest)
                # Calculate shortest path
                path = self._bfs_shortest_path(source, dest)
                if path:
                    connectivity_info['shortest_paths'][dest] = {
                        'path': path,
                        'length': len(path) - 1  # Number of hops
                    }
            else:
                connectivity_info['unreachable_destinations'].append(dest)
                warnings.append(f"Destination '{dest}' is not reachable from source '{source}'")
        
        # Warn if graph is not fully connected
        if not connectivity_info['graph_connected']:
            unreachable_count = len(self.graph.nodes) - len(reachable_nodes)
            warnings.append(f"Graph is not fully connected. {unreachable_count} nodes unreachable from source")
        
        return connectivity_info
    
    def _bfs_reachable(self, start_node: str) -> Set[str]:
        """
        Find all nodes reachable from start_node using BFS.
        
        Args:
            start_node: Starting node ID
        
        Returns:
            Set of reachable node IDs
        """
        if not self.graph.node_exists(start_node):
            return set()
        
        visited = set()
        queue = [start_node]
        visited.add(start_node)
        
        while queue:
            current = queue.pop(0)
            neighbors = self.graph.get_neighbors(current)
            
            for neighbor in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        
        return visited
    
    def _bfs_shortest_path(self, start: str, end: str) -> Optional[List[str]]:
        """
        Find shortest path between two nodes using BFS.
        
        Args:
            start: Start node ID
            end: End node ID
        
        Returns:
            List of node IDs representing the shortest path, or None if no path exists
        """
        if not self.graph.node_exists(start) or not self.graph.node_exists(end):
            return None
        
        if start == end:
            return [start]
        
        visited = set()
        queue = [(start, [start])]
        visited.add(start)
        
        while queue:
            current, path = queue.pop(0)
            neighbors = self.graph.get_neighbors(current)
            
            for neighbor in neighbors:
                if neighbor == end:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None  # No path found
    
    def get_topology_stats(self) -> Dict[str, Any]:
        """
        Get general topology statistics.
        
        Returns:
            Dictionary with topology statistics
        """
        nodes = self.graph.get_all_nodes()
        edges = self.graph.get_all_edges()
        
        # Count node types
        router_count = sum(1 for node in nodes if node.type == 'router')
        computer_count = sum(1 for node in nodes if node.type == 'computer')
        
        # Calculate degree statistics
        degrees = [len(self.graph.get_neighbors(node.id)) for node in nodes]
        avg_degree = sum(degrees) / len(degrees) if degrees else 0
        max_degree = max(degrees) if degrees else 0
        min_degree = min(degrees) if degrees else 0
        
        return {
            'total_nodes': len(nodes),
            'total_edges': len(edges),
            'router_count': router_count,
            'computer_count': computer_count,
            'avg_degree': avg_degree,
            'max_degree': max_degree,
            'min_degree': min_degree,
            'density': len(edges) / (len(nodes) * (len(nodes) - 1) / 2) if len(nodes) > 1 else 0
        }


def validate_topology_dict(
    topology_data: Dict[str, Any], 
    check_connectivity: bool = True
) -> Dict[str, Any]:
    """
    Convenience function to validate topology from dictionary data.
    
    Args:
        topology_data: Dictionary with 'nodes', 'edges', 'source', 'destinations'
        check_connectivity: Whether to check graph connectivity
    
    Returns:
        Validation results dictionary
    """
    try:
        # Create graph from data
        graph = NetworkGraph.from_dict(topology_data)
        
        # Extract source and destinations
        source = topology_data.get('source')
        destinations = topology_data.get('destinations', [])
        
        if not isinstance(destinations, list):
            destinations = [destinations] if destinations else []
        
        # Validate
        validator = TopologyValidator(graph)
        return validator.validate_topology(source, destinations, check_connectivity)
        
    except Exception as e:
        return {
            'valid': False,
            'errors': [f"Failed to parse topology data: {str(e)}"],
            'warnings': [],
            'connectivity': {}
        }