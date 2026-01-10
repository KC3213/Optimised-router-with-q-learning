"""
Flask application for Route Packet RL backend API.
Provides REST endpoints for topology management, training, and policy execution.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import threading
import traceback
from typing import Dict, Any, Optional

# Import our modules
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from env.network_graph import NetworkGraph
from env.routing_environment import RoutingEnvironment
from env.topology_validator import TopologyValidator, validate_topology_dict, ValidationError
from agent.q_learning_agent import QLearningAgent
from agent.training_manager import TrainingManager


# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Global storage for sessions
# In production, this should use Redis or a database
sessions: Dict[str, Dict[str, Any]] = {}
sessions_lock = threading.Lock()


# ============================================================================
# Helper Functions
# ============================================================================

def create_session_id() -> str:
    """Generate a unique session ID."""
    return str(uuid.uuid4())


def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    """Get session data by ID."""
    with sessions_lock:
        return sessions.get(session_id)


def store_session(session_id: str, data: Dict[str, Any]) -> None:
    """Store session data."""
    with sessions_lock:
        sessions[session_id] = data


def delete_session(session_id: str) -> None:
    """Delete session data."""
    with sessions_lock:
        if session_id in sessions:
            del sessions[session_id]


# ============================================================================
# API Routes
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'route-packet-rl-api',
        'active_sessions': len(sessions)
    }), 200


# Topology Management Endpoints
@app.route('/api/topology/load', methods=['POST'])
def load_topology():
    """
    Load topology from frontend with comprehensive validation.
    
    Expected JSON body:
    {
        "nodes": [...],
        "edges": [...],
        "source": "node_id",
        "destinations": ["node_id1", "node_id2"]
    }
    
    Returns:
    {
        "status": "success",
        "topology_id": "uuid",
        "message": "Topology loaded successfully",
        "validation": {...}
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'No JSON data provided',
                'error_type': 'invalid_request'
            }), 400
        
        # Validate required fields
        required_fields = ['nodes', 'edges', 'source', 'destinations']
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'status': 'error',
                'message': f'Missing required fields: {", ".join(missing_fields)}',
                'error_type': 'missing_fields',
                'missing_fields': missing_fields
            }), 400
        
        # Validate data types
        if not isinstance(data['nodes'], list):
            return jsonify({
                'status': 'error',
                'message': 'Field "nodes" must be a list',
                'error_type': 'invalid_data_type'
            }), 400
        
        if not isinstance(data['edges'], list):
            return jsonify({
                'status': 'error',
                'message': 'Field "edges" must be a list',
                'error_type': 'invalid_data_type'
            }), 400
        
        # Normalize destinations to list
        destinations = data['destinations']
        if not isinstance(destinations, list):
            destinations = [destinations] if destinations else []
        
        # Perform comprehensive topology validation
        validation_result = validate_topology_dict(data, check_connectivity=True)
        
        if not validation_result['valid']:
            return jsonify({
                'status': 'error',
                'message': 'Topology validation failed',
                'error_type': 'validation_failed',
                'validation': validation_result
            }), 400
        
        # Create NetworkGraph from topology data
        try:
            graph = NetworkGraph.from_dict({
                'nodes': data['nodes'],
                'edges': data['edges']
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to create graph: {str(e)}',
                'error_type': 'graph_creation_failed'
            }), 400
        
        # Create session
        topology_id = create_session_id()
        
        session_data = {
            'topology_id': topology_id,
            'graph': graph,
            'source': data['source'],
            'destinations': destinations,
            'topology_data': data,  # Store original data for save
            'validation_result': validation_result,  # Store validation results
            'created_at': None,  # Will be set when training starts
            'agent': None,
            'env': None,
            'training_manager': None
        }
        
        store_session(topology_id, session_data)
        
        return jsonify({
            'status': 'success',
            'topology_id': topology_id,
            'message': 'Topology loaded successfully',
            'validation': validation_result,
            'details': {
                'nodes': len(graph.nodes),
                'edges': len(graph.edges) // 2,  # Bidirectional edges
                'source': data['source'],
                'destinations': destinations
            }
        }), 200
        
    except ValidationError as e:
        return jsonify({
            'status': 'error',
            'message': f'Topology validation error: {str(e)}',
            'error_type': 'validation_error'
        }), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to load topology: {str(e)}',
            'error_type': 'internal_error'
        }), 500


@app.route('/api/topology/validate', methods=['POST'])
def validate_topology():
    """
    Validate topology without loading it into a session.
    
    Expected JSON body:
    {
        "nodes": [...],
        "edges": [...],
        "source": "node_id",
        "destinations": ["node_id1", "node_id2"]
    }
    
    Returns:
    {
        "status": "success",
        "validation": {...}
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'No JSON data provided',
                'error_type': 'invalid_request'
            }), 400
        
        # Perform topology validation
        validation_result = validate_topology_dict(data, check_connectivity=True)
        
        return jsonify({
            'status': 'success',
            'validation': validation_result
        }), 200
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to validate topology: {str(e)}',
            'error_type': 'internal_error'
        }), 500


@app.route('/api/topology/save', methods=['POST'])
def save_topology():
    """
    Save topology to return to frontend.
    
    Expected JSON body:
    {
        "topology_id": "uuid"
    }
    
    Returns:
    {
        "status": "success",
        "topology": {...}
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'topology_id' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing topology_id'
            }), 400
        
        topology_id = data['topology_id']
        session = get_session(topology_id)
        
        if not session:
            return jsonify({
                'status': 'error',
                'message': f'Topology not found: {topology_id}'
            }), 404
        
        # Return the topology data
        topology_data = session.get('topology_data', {})
        
        return jsonify({
            'status': 'success',
            'topology': topology_data
        }), 200
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to save topology: {str(e)}'
        }), 500


# Training Endpoints
@app.route('/api/training/start', methods=['POST'])
def start_training():
    """
    Start training on a loaded topology.
    
    Expected JSON body:
    {
        "topology_id": "uuid",
        "episodes": 1000,
        "hyperparameters": {
            "learning_rate": 0.1,
            "gamma": 0.99,
            "epsilon": 1.0,
            "epsilon_decay": 0.995,
            "epsilon_min": 0.01
        }
    }
    
    Returns:
    {
        "status": "training_started",  
        "session_id": "uuid"
    }
    """
    try:
        data = request.get_json()
        print("START TRAINING JSON BODY:", data)
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'No JSON data provided'
            }), 400
        
        # Validate required fields
        if 'topology_id' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing topology_id'
            }), 400
        
        topology_id = data['topology_id']
        session = get_session(topology_id)
        
        if not session:
            return jsonify({
                'status': 'error',
                'message': f'Topology not found: {topology_id}'
            }), 404
        
        # Get training parameters
        episodes = data.get('episodes', 1000)
        hyperparameters = data.get('hyperparameters', {})
        
        # Extract hyperparameters with defaults
        learning_rate = hyperparameters.get('learning_rate', 0.1)
        gamma = hyperparameters.get('gamma', 0.99)
        epsilon = hyperparameters.get('epsilon', 1.0)
        epsilon_decay = hyperparameters.get('epsilon_decay', 0.995)
        epsilon_min = hyperparameters.get('epsilon_min', 0.01)
        
        # Create environment and agent if not already created
        if session['env'] is None:
            graph = session['graph']
            source = session['source']
            destinations = session['destinations']
            
            try:
                env = RoutingEnvironment(graph, source, destinations)
                session['env'] = env
            except Exception as e:
                return jsonify({
                    'status': 'error',
                    'message': f'Failed to create environment: {str(e)}'
                }), 400
        
        if session['agent'] is None:
            agent = QLearningAgent(
                learning_rate=learning_rate,
                gamma=gamma,
                epsilon=epsilon,
                epsilon_decay=epsilon_decay,
                epsilon_min=epsilon_min
            )
            session['agent'] = agent
        else:
            # Reset agent for new training
            agent = session['agent']
            agent.reset_q_table()
            agent.epsilon = epsilon
        
        if session['training_manager'] is None:
            training_manager = TrainingManager(
                env=session['env'],
                agent=session['agent'],
                config={'max_steps_per_episode': 100}
            )
            session['training_manager'] = training_manager
        else:
            training_manager = session['training_manager']
            training_manager.reset_metrics()
        
        # Store updated session
        store_session(topology_id, session)
        
        # Start training in a separate thread
        def training_thread():
            try:
                training_manager.train(num_episodes=episodes)
            except Exception as e:
                print(f"Training error: {str(e)}")
                traceback.print_exc()
        
        thread = threading.Thread(target=training_thread, daemon=True)
        thread.start()
        
        return jsonify({
            'status': 'training_started',
            'session_id': topology_id,
            'message': f'Training started for {episodes} episodes',
            'hyperparameters': {
                'learning_rate': learning_rate,
                'gamma': gamma,
                'epsilon': epsilon,
                'epsilon_decay': epsilon_decay,
                'epsilon_min': epsilon_min
            }
        }), 200
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to start training: {str(e)}'
        }), 500


@app.route('/api/training/metrics/<session_id>', methods=['GET'])
def get_training_metrics(session_id: str):
    """
    Get current training metrics for a session.
    
    Returns:
    {
        "status": "success",
        "metrics": {
            "episode": 100,
            "total_episodes": 1000,
            "cumulative_reward": 85.5,
            "avg_reward": 78.2,
            "avg_path_length": 4.5,
            "success_rate": 92.5,
            "epsilon": 0.367,
            "q_table_size": 256
        }
    }
    """
    try:
        session = get_session(session_id)
        
        if not session:
            return jsonify({
                'status': 'error',
                'message': f'Session not found: {session_id}'
            }), 404
        
        training_manager = session.get('training_manager')
        
        if not training_manager:
            return jsonify({
                'status': 'error',
                'message': 'Training not initialized for this session'
            }), 400
        
        # Get current metrics
        metrics = training_manager.get_metrics()
        
        return jsonify({
            'status': 'success',
            'metrics': metrics
        }), 200
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to get metrics: {str(e)}'
        }), 500


@app.route('/api/training/stop/<session_id>', methods=['POST'])
def stop_training(session_id: str):
    """
    Stop training for a session.
    
    Returns:
    {
        "status": "stopped",
        "message": "Training stopped successfully"
    }
    """
    try:
        session = get_session(session_id)
        
        if not session:
            return jsonify({
                'status': 'error',
                'message': f'Session not found: {session_id}'
            }), 404
        
        training_manager = session.get('training_manager')
        
        if not training_manager:
            return jsonify({
                'status': 'error',
                'message': 'Training not initialized for this session'
            }), 400
        
        # Stop training
        training_manager.stop_training()
        
        # Get final metrics
        metrics = training_manager.get_metrics()
        
        return jsonify({
            'status': 'stopped',
            'message': 'Training stopped successfully',
            'final_metrics': metrics
        }), 200
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to stop training: {str(e)}'
        }), 500


# Policy Execution Endpoint
@app.route('/api/policy/execute/<session_id>', methods=['POST'])
def execute_policy(session_id: str):
    """
    Execute the learned policy for a session.
    
    Returns:
    {
        "status": "success",
        "path": ["node1", "node2", "node3"],
        "metrics": {
            "total_reward": 97.0,
            "steps": 3,
            "success": true,
            "path_length": 3
        }
    }
    """
    try:
        session = get_session(session_id)
        
        if not session:
            return jsonify({
                'status': 'error',
                'message': f'Session not found: {session_id}'
            }), 404
        
        training_manager = session.get('training_manager')
        
        if not training_manager:
            return jsonify({
                'status': 'error',
                'message': 'Training not initialized for this session'
            }), 400
        
        agent = session.get('agent')
        
        if not agent or agent.get_q_table_size() == 0:
            return jsonify({
                'status': 'error',
                'message': 'Agent has not been trained yet. Q-table is empty.'
            }), 400
        
        # Execute policy (deterministic, no exploration)
        result = training_manager.execute_policy(deterministic=True)
        
        return jsonify({
            'status': 'success',
            'path': result['path'],
            'metrics': result['metrics'],
            'total_reward': result['total_reward'],
            'steps': result['steps'],
            'success': result['success']
        }), 200
        
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to execute policy: {str(e)}'
        }), 500


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'status': 'error',
        'message': 'Internal server error',
        'details': str(error)
    }), 500


# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    print("Starting Route Packet RL API server...")
    print("API will be available at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
