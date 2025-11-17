"""
QLearningAgent class implementing Q-Learning algorithm (Temporal-Difference method).
Uses Q-table (dictionary) for state-action value storage.
"""

import random
import json
import pickle
from typing import Dict, List, Tuple, Any, Optional
import os


class QLearningAgent:
    """
    Q-Learning agent using tabular Q-table for routing decisions.
    
    Q-Learning Update Rule:
    Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]
    
    State: (current_node, destination) tuple
    Action: next_hop node (index into valid actions)
    
    Multi-destination support:
    For multi-destination routing, the state uses the current target destination.
    The Q-table learns optimal paths to each destination independently.
    When a destination is reached, the environment updates to the next destination.
    """
    
    def __init__(
        self,
        learning_rate: float = 0.1,
        gamma: float = 0.99,
        epsilon: float = 1.0,
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01
    ):
        """
        Initialize Q-Learning agent.
        
        Args:
            learning_rate: Learning rate (alpha) for Q-value updates
            gamma: Discount factor for future rewards
            epsilon: Initial exploration rate (1.0 = 100% random)
            epsilon_decay: Decay factor for epsilon per episode
            epsilon_min: Minimum exploration rate
        """
        self.q_table: Dict[Tuple[Tuple[str, str], str], float] = {}
        self.alpha = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        
        # Statistics
        self.total_updates = 0
    
    def get_q_value(self, state: Tuple[str, str], action: str) -> float:
        """
        Get Q-value for a state-action pair.
        
        Args:
            state: (current_node, destination) tuple
                   For multi-destination: destination is the current target
            action: Next hop node ID
        
        Returns:
            Q-value (default 0.0 if not seen before)
        """
        key = (state, action)
        return self.q_table.get(key, 0.0)
    
    def select_action(self, state: Tuple[str, str], valid_actions: List[str]) -> int:
        """
        Select action using epsilon-greedy policy.
        
        Args:
            state: Current state (current_node, destination)
            valid_actions: List of valid next-hop node IDs
        
        Returns:
            Index of selected action in valid_actions list
        """
        if not valid_actions:
            raise ValueError("No valid actions available")
        
        # Epsilon-greedy: explore with probability epsilon
        if random.random() < self.epsilon:
            # Explore: random action
            return random.randint(0, len(valid_actions) - 1)
        else:
            # Exploit: choose action with highest Q-value
            q_values = [self.get_q_value(state, action) for action in valid_actions]
            max_q = max(q_values)
            
            # Handle ties: randomly choose among actions with max Q-value
            best_actions = [i for i, q in enumerate(q_values) if q == max_q]
            return random.choice(best_actions)
    
    def update(
        self,
        state: Tuple[str, str],
        action: str,
        reward: float,
        next_state: Tuple[str, str],
        next_valid_actions: List[str],
        done: bool
    ) -> None:
        """
        Update Q-value using TD learning rule.
        
        Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]
        
        Args:
            state: Current state
            action: Action taken (next hop node ID)
            reward: Reward received
            next_state: Next state after taking action
            next_valid_actions: Valid actions from next state
            done: Whether episode is complete
        """
        current_q = self.get_q_value(state, action)
        
        if done:
            # Terminal state: no future rewards
            target_q = reward
        else:
            # Non-terminal: include discounted max future Q-value
            if next_valid_actions:
                max_next_q = max(
                    self.get_q_value(next_state, next_action)
                    for next_action in next_valid_actions
                )
            else:
                max_next_q = 0.0
            
            target_q = reward + self.gamma * max_next_q
        
        # TD update
        new_q = current_q + self.alpha * (target_q - current_q)
        
        # Store updated Q-value
        key = (state, action)
        self.q_table[key] = new_q
        self.total_updates += 1
    
    def decay_epsilon(self) -> None:
        """Decay exploration rate (epsilon) after each episode."""
        self.epsilon = max(self.epsilon * self.epsilon_decay, self.epsilon_min)
    
    def get_q_table_size(self) -> int:
        """Get the number of state-action pairs in Q-table."""
        return len(self.q_table)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get agent statistics.
        
        Returns:
            Dictionary with agent stats
        """
        return {
            'q_table_size': len(self.q_table),
            'epsilon': self.epsilon,
            'total_updates': self.total_updates,
            'learning_rate': self.alpha,
            'gamma': self.gamma
        }

    def save_q_table(self, filepath: str, format: str = 'json') -> None:
        """
        Save Q-table to file.
        
        Args:
            filepath: Path to save file
            format: File format ('json' or 'pickle')
        
        Raises:
            ValueError: If format is not supported
            IOError: If file cannot be written
        """
        if format not in ['json', 'pickle']:
            raise ValueError(f"Unsupported format: {format}. Use 'json' or 'pickle'")
        
        # Prepare data to save
        data = {
            'q_table': self._serialize_q_table(),
            'hyperparameters': {
                'learning_rate': self.alpha,
                'gamma': self.gamma,
                'epsilon': self.epsilon,
                'epsilon_decay': self.epsilon_decay,
                'epsilon_min': self.epsilon_min
            },
            'statistics': {
                'total_updates': self.total_updates,
                'q_table_size': len(self.q_table)
            }
        }
        
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            if format == 'json':
                with open(filepath, 'w') as f:
                    json.dump(data, f, indent=2)
            else:  # pickle
                with open(filepath, 'wb') as f:
                    pickle.dump(data, f)
                    
        except Exception as e:
            raise IOError(f"Failed to save Q-table to {filepath}: {str(e)}")
    
    def load_q_table(self, filepath: str, format: str = 'json') -> None:
        """
        Load Q-table from file.
        
        Args:
            filepath: Path to load file
            format: File format ('json' or 'pickle')
        
        Raises:
            ValueError: If format is not supported
            IOError: If file cannot be read
            FileNotFoundError: If file doesn't exist
        """
        if format not in ['json', 'pickle']:
            raise ValueError(f"Unsupported format: {format}. Use 'json' or 'pickle'")
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Q-table file not found: {filepath}")
        
        try:
            if format == 'json':
                with open(filepath, 'r') as f:
                    data = json.load(f)
            else:  # pickle
                with open(filepath, 'rb') as f:
                    data = pickle.load(f)
            
            # Restore Q-table
            self.q_table = self._deserialize_q_table(data['q_table'])
            
            # Restore hyperparameters
            hyperparams = data.get('hyperparameters', {})
            self.alpha = hyperparams.get('learning_rate', self.alpha)
            self.gamma = hyperparams.get('gamma', self.gamma)
            self.epsilon = hyperparams.get('epsilon', self.epsilon)
            self.epsilon_decay = hyperparams.get('epsilon_decay', self.epsilon_decay)
            self.epsilon_min = hyperparams.get('epsilon_min', self.epsilon_min)
            
            # Restore statistics
            stats = data.get('statistics', {})
            self.total_updates = stats.get('total_updates', 0)
            
        except Exception as e:
            raise IOError(f"Failed to load Q-table from {filepath}: {str(e)}")
    
    def _serialize_q_table(self) -> Dict[str, float]:
        """
        Convert Q-table to JSON-serializable format.
        
        Q-table keys are tuples: ((current_node, destination), action)
        JSON requires string keys, so we convert to string representation.
        
        Returns:
            Dictionary with string keys
        """
        serialized = {}
        for (state, action), q_value in self.q_table.items():
            # Convert ((current, dest), action) to string key
            key = f"{state[0]}|{state[1]}|{action}"
            serialized[key] = q_value
        return serialized
    
    def _deserialize_q_table(self, serialized: Dict[str, float]) -> Dict[Tuple[Tuple[str, str], str], float]:
        """
        Convert serialized Q-table back to original format.
        
        Args:
            serialized: Dictionary with string keys
        
        Returns:
            Q-table with tuple keys
        """
        q_table = {}
        for key, q_value in serialized.items():
            # Parse "current|dest|action" back to ((current, dest), action)
            parts = key.split('|')
            if len(parts) == 3:
                current_node, destination, action = parts
                state = (current_node, destination)
                q_table[(state, action)] = q_value
        return q_table
    
    def reset_q_table(self) -> None:
        """Reset Q-table to empty state (for starting fresh training)."""
        self.q_table = {}
        self.total_updates = 0
    
    def __repr__(self) -> str:
        """String representation of the agent."""
        return (f"QLearningAgent(q_table_size={len(self.q_table)}, "
                f"epsilon={self.epsilon:.3f}, "
                f"alpha={self.alpha}, "
                f"gamma={self.gamma})")
