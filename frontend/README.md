# Route Packet RL - Frontend

React-based frontend for the Route Packet Reinforcement Learning system.

## Features

- **Interactive Topology Canvas**: Visual network topology editor using vis-network
- **Node Management**: Add routers (circles) and computers (squares)
- **Edge Management**: Create bidirectional connections between nodes
- **Source/Destination Assignment**: Mark computers as source (green) or destinations (red)
- **Save/Load Topologies**: Export and import network topologies as JSON
- **Training Control**: Start/stop training with configurable hyperparameters
- **Real-time Metrics**: Display training progress and performance metrics

## Setup

Install dependencies:
```bash
npm install
```

## Development

Start the development server:
```bash
npm run dev
```

The app will be available at http://localhost:3000

## Usage

1. **Build Topology**:
   - Click "Add Router" or "Add Computer" then click on canvas to place nodes
   - Click "Add Connection" then click two nodes to connect them
   - Right-click nodes or edges to delete them

2. **Set Source/Destination**:
   - Select a computer node
   - Click "Set Source" to mark it as the packet source (green)
   - Click "Set Destination" to mark it as a destination (red)
   - Multiple destinations are supported

3. **Train Agent**:
   - Configure hyperparameters (episodes, learning rate, etc.)
   - Click "Start Training" to begin Q-Learning
   - Monitor real-time metrics during training
   - Click "Stop Training" to halt early

4. **Execute Policy**:
   - After training, click "Execute Policy" to see the learned routing path
   - The path will be displayed in the console (animation coming in task 7.4)

5. **Save/Load**:
   - Click "Save Topology" to download the current network as JSON
   - Click "Load Topology" to import a previously saved topology

## Components

- **App.jsx**: Main application with state management
- **TopologyCanvas.jsx**: Interactive network visualization and editing
- **ControlPanel.jsx**: Training controls and topology management
- **MetricsDisplay.jsx**: Real-time training metrics display

## API Integration

The frontend connects to the Flask backend at `http://localhost:5000/api`:
- `POST /api/training/start` - Start training
- `GET /api/training/metrics/{session_id}` - Get training metrics
- `POST /api/training/stop/{session_id}` - Stop training
- `POST /api/policy/execute/{session_id}` - Execute learned policy
