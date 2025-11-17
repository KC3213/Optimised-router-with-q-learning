import { useState, useRef } from 'react'
import TopologyCanvas from './components/TopologyCanvas'
import ControlPanel from './components/ControlPanel'
import MetricsDisplay from './components/MetricsDisplay'
import ErrorDisplay from './components/ErrorDisplay'
import './App.css'

function App() {
  // Topology state
  const [nodes, setNodes] = useState([])
  const [edges, setEdges] = useState([])
  const [source, setSource] = useState(null)
  const [destinations, setDestinations] = useState([])
  
  // Training state
  const [isTraining, setIsTraining] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  
  // Metrics state
  const [metrics, setMetrics] = useState({
    episode: 0,
    total_episodes: 0,
    cumulative_reward: 0,
    avg_reward: 0,
    epsilon: 1.0,
    avg_path_length: 0,
    success_rate: 0
  })

  // Error state
  const [error, setError] = useState(null)
  const [errorType, setErrorType] = useState('error')

  // Reference to TopologyCanvas animation function
  const canvasAnimationRef = useRef(null)

  // Error handling functions
  const showError = (message, type = 'error') => {
    setError(message)
    setErrorType(type)
  }

  const clearError = () => {
    setError(null)
    setErrorType('error')
  }

  return (
    <div className="app">
      <div className="app-header">
        <h1>Route Packet Reinforcement Learning</h1>
      </div>
      <div className="app-content">
        <div className="left-panel">
          <ControlPanel
            nodes={nodes}
            edges={edges}
            source={source}
            destinations={destinations}
            isTraining={isTraining}
            sessionId={sessionId}
            setNodes={setNodes}
            setEdges={setEdges}
            setSource={setSource}
            setDestinations={setDestinations}
            setIsTraining={setIsTraining}
            setSessionId={setSessionId}
            setMetrics={setMetrics}
            canvasAnimationRef={canvasAnimationRef}
            showError={showError}
          />
          <MetricsDisplay metrics={metrics} isTraining={isTraining} />
        </div>
        <div className="canvas-container">
          <TopologyCanvas
            nodes={nodes}
            edges={edges}
            source={source}
            destinations={destinations}
            setNodes={setNodes}
            setEdges={setEdges}
            setSource={setSource}
            setDestinations={setDestinations}
            canvasAnimationRef={canvasAnimationRef}
            showError={showError}
          />
        </div>
      </div>
      
      <ErrorDisplay 
        error={error} 
        type={errorType}
        onClose={clearError} 
      />
    </div>
  )
}

export default App
