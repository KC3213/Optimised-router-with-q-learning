# Route Packet RL - Backend API

Flask REST API for the Route Packet Reinforcement Learning system.

## Overview

This API provides endpoints for:
- Loading and saving network topologies
- Training Q-Learning agents on routing problems
- Executing learned routing policies
- Monitoring training progress

## Installation

```bash
cd backend
pip install -r requirements.txt
```

## Running the Server

```bash
python backend/api/app.py
```

The server will start on `http://localhost:5000`

## API Endpoints

### Health Check

**GET** `/api/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "route-packet-rl-api",
  "active_sessions": 0
}
```

---

### Load Topology

**POST** `/api/topology/load`

Load a network topology from the frontend.

**Request Body:**
```json
{
  "nodes": [
    {
      "id": "A",
      "type": "computer",
      "label": "Computer A",
      "role": "source"
    },
    {
      "id": "R1",
      "type": "router",
      "label": "Router 1",
      "role": "none"
    },
    {
      "id": "B",
      "type": "computer",
      "label": "Computer B",
      "role": "destination"
    }
  ],
  "edges": [
    {
      "source": "A",
      "target": "R1",
      "weight": 1.0
    },
    {
      "source": "R1",
      "target": "B",
      "weight": 1.0
    }
  ],
  "source": "A",
  "destinations": ["B"]
}
```

**Response:**
```json
{
  "status": "success",
  "topology_id": "uuid-string",
  "message": "Topology loaded successfully",
  "details": {
    "nodes": 3,
    "edges": 2,
    "source": "A",
    "destinations": ["B"]
  }
}
```

---

### Save Topology

**POST** `/api/topology/save`

Retrieve a previously loaded topology.

**Request Body:**
```json
{
  "topology_id": "uuid-string"
}
```

**Response:**
```json
{
  "status": "success",
  "topology": {
    "nodes": [...],
    "edges": [...],
    "source": "A",
    "destinations": ["B"]
  }
}
```

---

### Start Training

**POST** `/api/training/start`

Start Q-Learning training on a loaded topology.

**Request Body:**
```json
{
  "topology_id": "uuid-string",
  "episodes": 1000,
  "hyperparameters": {
    "learning_rate": 0.1,
    "gamma": 0.99,
    "epsilon": 1.0,
    "epsilon_decay": 0.995,
    "epsilon_min": 0.01
  }
}
```

**Response:**
```json
{
  "status": "training_started",
  "session_id": "uuid-string",
  "message": "Training started for 1000 episodes",
  "hyperparameters": {
    "learning_rate": 0.1,
    "gamma": 0.99,
    "epsilon": 1.0,
    "epsilon_decay": 0.995,
    "epsilon_min": 0.01
  }
}
```

---

### Get Training Metrics

**GET** `/api/training/metrics/{session_id}`

Get current training metrics for a session.

**Response:**
```json
{
  "status": "success",
  "metrics": {
    "episode": 500,
    "total_episodes": 1000,
    "cumulative_reward": 97.0,
    "avg_reward": 85.5,
    "avg_path_length": 3.2,
    "success_rate": 95.5,
    "epsilon": 0.367,
    "q_table_size": 256,
    "is_training": true
  }
}
```

---

### Stop Training

**POST** `/api/training/stop/{session_id}`

Stop training for a session.

**Response:**
```json
{
  "status": "stopped",
  "message": "Training stopped successfully",
  "final_metrics": {
    "episode": 750,
    "total_episodes": 1000,
    ...
  }
}
```

---

### Execute Policy

**POST** `/api/policy/execute/{session_id}`

Execute the learned routing policy.

**Response:**
```json
{
  "status": "success",
  "path": ["A", "R1", "B"],
  "total_reward": 98.0,
  "steps": 2,
  "success": true,
  "metrics": {
    "path_length": 3,
    "destination": "B",
    "source": "A",
    "reason": "destination_reached"
  }
}
```

---

## Error Responses

All endpoints return error responses in the following format:

```json
{
  "status": "error",
  "message": "Error description"
}
```

Common HTTP status codes:
- `400` - Bad Request (invalid input)
- `404` - Not Found (session/topology not found)
- `500` - Internal Server Error

## Testing

Run the test script to verify all endpoints:

```bash
# Start the server first
python backend/api/app.py

# In another terminal, run tests
python backend/test_api.py
```

## Architecture

The API uses:
- **Flask** for the web framework
- **Flask-CORS** for cross-origin requests
- **Threading** for non-blocking training
- **In-memory sessions** for storing topology and training state

### Session Management

Each loaded topology creates a session that stores:
- Network graph
- Source and destination nodes
- Q-Learning agent
- Routing environment
- Training manager
- Training metrics

Sessions are stored in memory and identified by UUID.

## Development

To add new endpoints:

1. Define the route in `app.py`
2. Implement the handler function
3. Add error handling
4. Update this README
5. Add tests to `test_api.py`

## Notes

- Training runs in a background thread to avoid blocking the API
- Sessions are stored in memory (not persistent across restarts)
- For production, consider using Redis or a database for session storage
- The API supports CORS for frontend integration
