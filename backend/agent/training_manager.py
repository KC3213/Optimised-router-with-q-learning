"""
TrainingManager class for orchestrating Q-Learning training loop.
Manages training episodes, tracks metrics, and executes learned policies.
"""

from typing import Dict, List, Any, Optional, Callable
import time
import sys
import os

# Handle imports for both direct execution and module import
try:
    from env.routing_environment import RoutingEnvironment
    from agent.q_learning_agent import QLearningAgent
except ImportError:
    # Try relative imports
    from ..env.routing_environment import RoutingEnvironment
    from .q_learning_agent import QLearningAgent


class TrainingManager:
    """
    Manages the Q-Learning training process for network routing.
    
    Responsibilities:
    - Run training episodes with Q-Learning algorithm
    - Track and report training metrics
    - Execute learned policies (greedy/deterministic)
    - Manage training state and hyperparameters
    """
    
    def __init__(
        self,
        env: RoutingEnvironment,
        agent: QLearningAgent,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize TrainingManager.
        
        Args:
            env: RoutingEnvironment instance
            agent: QLearningAgent instance
            config: Optional configuration dictionary with hyperparameters
        """
        self.env = env
        self.agent = agent
        self.config = config or {}
        
        # Training state
        self.current_episode = 0
        self.total_episodes = 0
        self.is_training = False
        
        # Metrics tracking
        self.episode_rewards: List[float] = []
        self.episode_lengths: List[int] = []
        self.success_count = 0
        self.episode_epsilons: List[float] = []
        
        # Configuration
        self.max_steps_per_episode = self.config.get('max_steps_per_episode', 100)
        self.metrics_window = self.config.get('metrics_window', 100)  # For moving averages
        
        # Set max steps in environment
        self.env.set_max_steps(self.max_steps_per_episode)
    
    def train(
        self,
        num_episodes: int,
        callback: Optional[Callable[[Dict[str, Any]], None]] = None,
        callback_frequency: int = 10
    ) -> Dict[str, Any]:
        """
        Run Q-Learning training loop for specified number of episodes.
        
        Training Algorithm:
        For each episode:
          1. Reset environment to source node
          2. While not done and steps < max_steps:
             a. Get valid actions (neighbors)
             b. Select action using epsilon-greedy policy
             c. Execute action and observe reward, next_state
             d. Update Q-table using TD rule
             e. Move to next state
          3. Decay epsilon
          4. Track metrics
        
        Args:
            num_episodes: Number of training episodes to run
            callback: Optional function to call periodically with metrics
            callback_frequency: How often to call callback (every N episodes)
        
        Returns:
            Dictionary with final training metrics
        """
        if num_episodes <= 0:
            raise ValueError("num_episodes must be positive")
        
        self.is_training = True
        self.total_episodes = num_episodes
        start_time = time.time()
        
        try:
            for episode in range(num_episodes):
                self.current_episode = episode + 1
                
                # Run one episode
                episode_reward, episode_length, success = self._run_episode()
                
                # Track metrics
                self.episode_rewards.append(episode_reward)
                self.episode_lengths.append(episode_length)
                self.episode_epsilons.append(self.agent.epsilon)
                if success:
                    self.success_count += 1
                
                # Decay exploration rate
                self.agent.decay_epsilon()
                
                # Call callback if provided
                if callback and (episode + 1) % callback_frequency == 0:
                    metrics = self.get_metrics()
                    callback(metrics)
        
        finally:
            self.is_training = False
        
        # Calculate final metrics
        training_time = time.time() - start_time
        final_metrics = self.get_metrics()
        final_metrics['training_time_seconds'] = training_time
        final_metrics['episodes_per_second'] = num_episodes / training_time if training_time > 0 else 0
        
        return final_metrics
    
    def _run_episode(self) -> tuple[float, int, bool]:
        """
        Run a single training episode.
        
        Returns:
            Tuple of (total_reward, episode_length, success)
        """
        # Reset environment
        state = self.env.reset()
        done = False
        total_reward = 0.0
        steps = 0
        
        while not done and steps < self.max_steps_per_episode:
            # Get valid actions
            valid_actions = self.env.get_valid_actions()
            
            if not valid_actions:
                # Dead end - episode ends
                break
            
            # Select action using epsilon-greedy policy
            action_idx = self.agent.select_action(state, valid_actions)
            action = valid_actions[action_idx]
            
            # Execute action
            next_state, reward, done, info = self.env.step(action_idx)
            total_reward += reward
            steps += 1
            
            # Get valid actions from next state
            next_valid_actions = self.env.get_valid_actions()
            
            # Update Q-table
            self.agent.update(state, action, reward, next_state, next_valid_actions, done)
            
            # Move to next state
            state = next_state
        
        # Check if episode was successful (all destinations reached)
        success = done and info.get('reason') in ['destination_reached', 'all_destinations_reached']
        
        return total_reward, steps, success
    
    def execute_policy(self, deterministic: bool = True) -> Dict[str, Any]:
        """
        Execute the learned policy (greedy, no exploration).
        
        Args:
            deterministic: If True, always select best action (epsilon=0)
        
        Returns:
            Dictionary with execution results:
            - path: List of node IDs in the path taken
            - total_reward: Total reward accumulated
            - steps: Number of steps taken
            - success: Whether destination was reached
            - metrics: Additional execution metrics
        """
        # Save current epsilon
        original_epsilon = self.agent.epsilon
        
        try:
            # Set epsilon to 0 for deterministic execution
            if deterministic:
                self.agent.epsilon = 0.0
            
            # Reset environment
            state = self.env.reset()
            done = False
            total_reward = 0.0
            steps = 0
            path = [state[0]]  # Start with source node
            
            while not done and steps < self.max_steps_per_episode:
                # Get valid actions
                valid_actions = self.env.get_valid_actions()
                
                if not valid_actions:
                    break
                
                # Select best action (greedy)
                action_idx = self.agent.select_action(state, valid_actions)
                action = valid_actions[action_idx]
                
                # Execute action
                next_state, reward, done, info = self.env.step(action_idx)
                total_reward += reward
                steps += 1
                path.append(next_state[0])  # Add current node to path
                
                # Move to next state
                state = next_state
            
            # Check success (all destinations reached)
            success = done and info.get('reason') in ['destination_reached', 'all_destinations_reached']
            
            return {
                'path': path,
                'total_reward': total_reward,
                'steps': steps,
                'success': success,
                'metrics': {
                    'path_length': len(path),
                    'destinations': self.env.destinations,
                    'visited_destinations': info.get('visited_destinations', []),
                    'source': self.env.source,
                    'reason': info.get('reason', 'unknown')
                }
            }
        
        finally:
            # Restore original epsilon
            self.agent.epsilon = original_epsilon
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get current training metrics.
        
        Returns:
            Dictionary with training metrics:
            - episode: Current episode number
            - total_episodes: Total episodes to train
            - cumulative_reward: Reward for most recent episode
            - avg_reward: Average reward over recent episodes
            - avg_path_length: Average path length over recent episodes
            - success_rate: Percentage of successful episodes
            - epsilon: Current exploration rate
            - q_table_size: Number of state-action pairs learned
        """
        # Calculate moving averages over recent episodes
        window_size = min(self.metrics_window, len(self.episode_rewards))
        
        if window_size > 0:
            recent_rewards = self.episode_rewards[-window_size:]
            recent_lengths = self.episode_lengths[-window_size:]
            avg_reward = sum(recent_rewards) / len(recent_rewards)
            avg_path_length = sum(recent_lengths) / len(recent_lengths)
        else:
            avg_reward = 0.0
            avg_path_length = 0.0
        
        # Calculate success rate
        total_episodes_run = len(self.episode_rewards)
        success_rate = (self.success_count / total_episodes_run * 100) if total_episodes_run > 0 else 0.0
        
        # Get most recent episode reward
        cumulative_reward = self.episode_rewards[-1] if self.episode_rewards else 0.0
        
        return {
            'episode': self.current_episode,
            'total_episodes': self.total_episodes,
            'cumulative_reward': cumulative_reward,
            'avg_reward': avg_reward,
            'avg_path_length': avg_path_length,
            'success_rate': success_rate,
            'epsilon': self.agent.epsilon,
            'q_table_size': self.agent.get_q_table_size(),
            'is_training': self.is_training
        }
    
    def get_training_history(self) -> Dict[str, List]:
        """
        Get complete training history.
        
        Returns:
            Dictionary with lists of historical metrics
        """
        return {
            'episode_rewards': self.episode_rewards.copy(),
            'episode_lengths': self.episode_lengths.copy(),
            'episode_epsilons': self.episode_epsilons.copy(),
            'success_count': self.success_count,
            'total_episodes': len(self.episode_rewards)
        }
    
    def reset_metrics(self) -> None:
        """Reset all training metrics (for starting fresh training)."""
        self.current_episode = 0
        self.total_episodes = 0
        self.episode_rewards = []
        self.episode_lengths = []
        self.success_count = 0
        self.episode_epsilons = []
    
    def stop_training(self) -> None:
        """Stop training (sets flag to stop after current episode)."""
        self.is_training = False
    
    def __repr__(self) -> str:
        """String representation of the training manager."""
        return (f"TrainingManager(episode={self.current_episode}/{self.total_episodes}, "
                f"success_rate={self.success_count/max(1, len(self.episode_rewards))*100:.1f}%, "
                f"q_table_size={self.agent.get_q_table_size()})")
