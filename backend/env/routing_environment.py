"""
RoutingEnvironment class implementing OpenAI Gym-style interface.
Simulates packet routing through a network topology.
"""

from typing import List, Tuple, Dict, Any, Optional, Set
from .network_graph import NetworkGraph


class RoutingEnvironment:
    """
    OpenAI Gym-style environment for network packet routing.
    
    State: (current_node_id, destination_node_id) tuple
    Action: next_hop node_id (integer index into valid actions list)
    Reward: +100 for reaching destination, -50 for loops, -1 per hop
    """
    
    def __init__(self, graph: NetworkGraph, source: str, destinations: List[str]):
        """
        Initialize the routing environment.
        
        Args:
            graph: NetworkGraph representing the network topology
            source: Source node ID (starting point)
            destinations: List of destination node IDs (targets)
        """
        self.graph = graph
        self.source = source
        self.destinations = destinations if isinstance(destinations, list) else [destinations]
        
        # Validate source and destinations
        if not self.graph.node_exists(source):
            raise ValueError(f"Source node {source} does not exist in graph")
        for dest in self.destinations:
            if not self.graph.node_exists(dest):
                raise ValueError(f"Destination node {dest} does not exist in graph")
        
        # Episode state
        self.current_node: Optional[str] = None
        self.current_destination: Optional[str] = None
        self.visited_nodes: Set[str] = set()
        self.visited_destinations: Set[str] = set()  # Track visited destinations
        self.remaining_destinations: List[str] = []  # Destinations not yet visited
        self.step_count: int = 0
        self.max_steps: int = 100  # Prevent infinite loops
        self.done: bool = False
        self.total_reward: float = 0.0
        self.path: List[str] = []
    
    def reset(self) -> Tuple[str, str]:
        """
        Reset the environment to initial state.
        
        Returns:
            Initial state as (current_node, destination) tuple
        """
        self.current_node = self.source
        self.visited_destinations = set()
        self.remaining_destinations = self.destinations.copy()
        self.current_destination = self.remaining_destinations[0] if self.remaining_destinations else None
        self.visited_nodes = {self.source}
        self.step_count = 0
        self.done = False
        self.total_reward = 0.0
        self.path = [self.source]
        
        return self._get_state()
    
    def _get_state(self) -> Tuple[str, str]:
        """
        Get current state representation.
        
        Returns:
            State as (current_node, destination) tuple
        """
        return (self.current_node, self.current_destination)
    
    def get_valid_actions(self) -> List[str]:
        """
        Get list of valid actions (neighbor nodes) from current position.
        
        Returns:
            List of neighbor node IDs that can be moved to
        """
        if self.done or self.current_node is None:
            return []
        
        return self.graph.get_neighbors(self.current_node)
    
    def step(self, action: int) -> Tuple[Tuple[str, str], float, bool, Dict[str, Any]]:
        """
        Execute one step in the environment.
        
        Args:
            action: Index into valid_actions list (which neighbor to move to)
        
        Returns:
            Tuple of (next_state, reward, done, info)
            - next_state: (current_node, destination) tuple
            - reward: Reward for this step
            - done: Whether episode is complete
            - info: Additional information dictionary
        """
        if self.done:
            raise RuntimeError("Episode is done. Call reset() to start a new episode.")
        
        valid_actions = self.get_valid_actions()
        
        if not valid_actions:
            # No valid actions (dead end)
            self.done = True
            reward = -100
            self.total_reward += reward
            info = {
                'reason': 'dead_end',
                'path': self.path,
                'steps': self.step_count
            }
            return self._get_state(), reward, self.done, info
        
        if action < 0 or action >= len(valid_actions):
            raise ValueError(f"Invalid action {action}. Valid range: 0-{len(valid_actions)-1}")
        
        # Get the next node to move to
        next_node = valid_actions[action]
        
        # Calculate reward
        reward = self._calculate_reward(next_node)
        self.total_reward += reward
        
        # Update state
        self.current_node = next_node
        self.visited_nodes.add(next_node)
        self.path.append(next_node)
        self.step_count += 1
        
        # Check if reached a destination
        if next_node in self.remaining_destinations:
            self.visited_destinations.add(next_node)
            self.remaining_destinations.remove(next_node)
            
            # Update current destination to next unvisited one
            if self.remaining_destinations:
                self.current_destination = self.remaining_destinations[0]
            else:
                # All destinations reached
                self.done = True
                info = {
                    'reason': 'all_destinations_reached',
                    'path': self.path,
                    'steps': self.step_count,
                    'total_reward': self.total_reward,
                    'visited_destinations': list(self.visited_destinations)
                }
                return self._get_state(), reward, self.done, info
        
        # Check termination conditions
        if self.step_count >= self.max_steps:
            self.done = True
            reward = -100  # Additional penalty for timeout
            self.total_reward += reward
            info = {
                'reason': 'max_steps_exceeded',
                'path': self.path,
                'steps': self.step_count,
                'visited_destinations': list(self.visited_destinations)
            }
        else:
            info = {
                'path': self.path,
                'steps': self.step_count,
                'visited_destinations': list(self.visited_destinations)
            }
        
        return self._get_state(), reward, self.done, info

    def _calculate_reward(self, next_node: str) -> float:
        """
        Calculate reward for moving to next_node.
        
        Reward structure:
        - +100: Reaching any unvisited destination
        - -50: Revisiting a node (loop detection)
        - -1: Normal hop (encourages shorter paths)
        
        Args:
            next_node: The node being moved to
        
        Returns:
            Reward value
        """
        # Check if reached any unvisited destination
        if next_node in self.remaining_destinations:
            return 100.0
        
        # Check if revisiting a node (loop)
        if next_node in self.visited_nodes:
            return -50.0
        
        # Normal hop penalty (encourages shorter paths)
        return -1.0
    
    def render(self, mode: str = 'human') -> None:
        """
        Render the current state (for debugging).
        
        Args:
            mode: Rendering mode ('human' for text output)
        """
        if mode == 'human':
            print(f"Current Node: {self.current_node}")
            print(f"Destination: {self.current_destination}")
            print(f"Steps: {self.step_count}/{self.max_steps}")
            print(f"Path: {' -> '.join(self.path)}")
            print(f"Total Reward: {self.total_reward}")
            print(f"Valid Actions: {self.get_valid_actions()}")
            print(f"Done: {self.done}")
    
    def get_episode_info(self) -> Dict[str, Any]:
        """
        Get information about the current episode.
        
        Returns:
            Dictionary with episode statistics
        """
        return {
            'source': self.source,
            'destinations': self.destinations,
            'current_destination': self.current_destination,
            'current_node': self.current_node,
            'path': self.path,
            'steps': self.step_count,
            'total_reward': self.total_reward,
            'done': self.done,
            'visited_nodes': list(self.visited_nodes),
            'visited_destinations': list(self.visited_destinations),
            'remaining_destinations': self.remaining_destinations.copy()
        }
    
    def set_max_steps(self, max_steps: int) -> None:
        """
        Set maximum steps per episode.
        
        Args:
            max_steps: Maximum number of steps allowed
        """
        if max_steps <= 0:
            raise ValueError("max_steps must be positive")
        self.max_steps = max_steps
    
    def __repr__(self) -> str:
        """String representation of the environment."""
        return (f"RoutingEnvironment(source={self.source}, "
                f"destinations={self.destinations}, "
                f"nodes={len(self.graph)}, "
                f"current={self.current_node})")
