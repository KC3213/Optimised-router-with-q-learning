# Route Packet RL - Network Routing with Reinforcement Learning

An interactive web application that visualizes reinforcement learning agents learning to route packets through network topologies.

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Installation

1. **Install Backend Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

2. **Install Frontend Dependencies**
```bash
cd frontend
npm install
```

### Running the Application

#### Option 1: Run Both (Recommended)

**Terminal 1 - Backend API:**
```bash
cd backend
python run_api.py
```
Backend will run on `http://localhost:5000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
Frontend will run on `http://localhost:5173`

#### Option 2: Backend Only (For Testing)

```bash
cd backend
python test_core_integration.py
```

## How to Use

### 1. Create Your Network Topology

- Click on the canvas to add nodes
- Select node type: Computer (endpoints) or Router
- Click between nodes to create connections
- Set source (where packets start) and destination (where they should go)

### 2. Configure Training

- Set number of episodes (100-500 recommended)
- Adjust hyperparameters:
  - **Learning Rate** (0.1): How fast the agent learns
  - **Gamma** (0.99): Future reward discount factor
  - **Epsilon** (1.0): Initial exploration rate
  - **Epsilon Decay** (0.995): How fast exploration decreases

### 3. Train the Agent

- Click "Start Training"
- Watch metrics update in real-time:
  - Success rate
  - Average path length
  - Q-table size
  - Reward trends

### 4. Execute Learned Policy

- Click "Execute Policy" after training
- Watch the packet animate along the learned path
- Green path = successful route to destination

### 5. Save/Load Topologies

- Save your topology for later use
- Load existing topologies to continue training

## Example Workflows

### Simple 4-Node Network
```
Computer A → Router 1 → Router 2 → Computer B
```
- Training: 50-100 episodes
- Expected: 100% success rate
- Path: Direct route through both routers

### Complex Multi-Path Network
```
Source → Multiple routers with alternate paths → Destination
```
- Training: 200-500 episodes
- Expected: Agent finds shortest path
- Learns to avoid longer routes

### Multi-Destination Network
```
Source → Routers → Multiple Destinations
```
- Training: 300-500 episodes
- Agent learns to visit all destinations

## Testing

### Run All Integration Tests
```bash
cd backend
python test_core_integration.py
```

### Run API Tests (requires running server)
```bash
# Terminal 1
cd backend
python run_api.py

# Terminal 2
cd backend
python test_integration.py
```

### Test Results
See `backend/TEST_RESULTS.md` for detailed test coverage and results.

## Project Structure

```
route-packet-rl/
├── backend/
│   ├── env/                    # Environment (graph, routing)
│   ├── agent/                  # Q-Learning agent
│   ├── api/                    # Flask REST API
│   ├── test_*.py              # Test files
│   └── run_api.py             # API server entry point
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── services/          # API client
│   │   └── App.js            # Main application
│   └── package.json
└── .kiro/specs/               # Design documentation
```

## Key Features

✓ Interactive network topology editor
✓ Real-time training visualization
✓ Q-Learning reinforcement learning
✓ Multi-destination routing support
✓ Save/load topologies
✓ Path animation
✓ Comprehensive metrics dashboard

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (need 3.8+)
- Install dependencies: `pip install -r backend/requirements.txt`
- Check port 5000 is available

### Frontend won't start
- Check Node version: `node --version` (need 16+)
- Install dependencies: `npm install` in frontend/
- Check port 3000 is available

### Training not working
- Ensure source and destination are set
- Check graph connectivity (nodes must be connected)
- Verify source/destination are computer nodes (not routers)

### Agent not learning
- Increase number of episodes
- Try higher learning rate (0.2-0.3)
- Check if destination is reachable from source

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/topology/load` - Load topology
- `POST /api/topology/save` - Save topology
- `POST /api/training/start` - Start training
- `GET /api/training/metrics/:id` - Get training metrics
- `POST /api/training/stop/:id` - Stop training
- `POST /api/policy/execute/:id` - Execute learned policy

See `backend/api/README.md` for detailed API documentation.

## Learning Resources

### Understanding Q-Learning
- Agent learns state-action values (Q-values)
- Explores network randomly at first (high epsilon)
- Gradually exploits learned knowledge (epsilon decay)
- Updates Q-values based on rewards received

### Metrics Explained
- **Success Rate**: % of episodes reaching destination
- **Average Path Length**: Mean hops to destination
- **Q-table Size**: Number of learned state-action pairs
- **Epsilon**: Current exploration rate (1.0 = random, 0.0 = greedy)

## Contributing

This project was built using spec-driven development. See `.kiro/specs/route-packet-rl/` for:
- `requirements.md` - Feature requirements
- `design.md` - System architecture
- `tasks.md` - Implementation plan

## License

MIT License - See LICENSE file for details
