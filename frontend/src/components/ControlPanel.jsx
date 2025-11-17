import { useState, useRef } from 'react'
import { validateTopology, validateTrainingParameters } from '../utils/graphValidation'
import './ControlPanel.css'

function ControlPanel({ 
  nodes, edges, source, destinations, isTraining, sessionId,
  setNodes, setEdges, setSource, setDestinations, setIsTraining, setSessionId, setMetrics,
  canvasAnimationRef, showError
}) {
  const fileInputRef = useRef(null)
  const [episodes, setEpisodes] = useState(1000)
  const [learningRate, setLearningRate] = useState(0.1)
  const [gamma, setGamma] = useState(0.99)
  const [epsilon, setEpsilon] = useState(1.0)
  const [inputErrors, setInputErrors] = useState({})

  // Input validation functions
  const validateEpisodes = (value) => {
    const num = parseInt(value)
    if (isNaN(num) || num <= 0) {
      return 'Episodes must be a positive integer'
    }
    if (num > 100000) {
      return 'Episodes cannot exceed 100,000'
    }
    return null
  }

  const validateLearningRate = (value) => {
    const num = parseFloat(value)
    if (isNaN(num) || num <= 0 || num > 1) {
      return 'Learning rate must be between 0 and 1'
    }
    return null
  }

  const validateGamma = (value) => {
    const num = parseFloat(value)
    if (isNaN(num) || num < 0 || num > 1) {
      return 'Discount factor must be between 0 and 1'
    }
    return null
  }

  const validateEpsilon = (value) => {
    const num = parseFloat(value)
    if (isNaN(num) || num < 0 || num > 1) {
      return 'Epsilon must be between 0 and 1'
    }
    return null
  }

  // Handle input changes with validation
  const handleEpisodesChange = (e) => {
    const value = e.target.value
    setEpisodes(value === '' ? '' : parseInt(value))
    
    const error = validateEpisodes(value)
    setInputErrors(prev => ({
      ...prev,
      episodes: error
    }))
  }

  const handleLearningRateChange = (e) => {
    const value = e.target.value
    setLearningRate(value === '' ? '' : parseFloat(value))
    
    const error = validateLearningRate(value)
    setInputErrors(prev => ({
      ...prev,
      learningRate: error
    }))
  }

  const handleGammaChange = (e) => {
    const value = e.target.value
    setGamma(value === '' ? '' : parseFloat(value))
    
    const error = validateGamma(value)
    setInputErrors(prev => ({
      ...prev,
      gamma: error
    }))
  }

  const handleEpsilonChange = (e) => {
    const value = e.target.value
    setEpsilon(value === '' ? '' : parseFloat(value))
    
    const error = validateEpsilon(value)
    setInputErrors(prev => ({
      ...prev,
      epsilon: error
    }))
  }

  const saveTopology = () => {
    const topology = {
      nodes: nodes,
      edges: edges,
      source: source,
      destinations: destinations
    }
    
    const dataStr = JSON.stringify(topology, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `topology-${Date.now()}.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const loadTopology = (event) => {
    const file = event.target.files[0]
    if (!file) return

    // Validate file type
    if (!file.name.toLowerCase().endsWith('.json')) {
      showError('Please select a valid JSON file.', 'error')
      event.target.value = ''
      return
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      showError('File is too large. Please select a file smaller than 10MB.', 'error')
      event.target.value = ''
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const topology = JSON.parse(e.target.result)
        
        // Validate topology structure
        if (!topology || typeof topology !== 'object') {
          throw new Error('Invalid topology format')
        }

        if (!Array.isArray(topology.nodes)) {
          throw new Error('Topology must contain a nodes array')
        }

        if (!Array.isArray(topology.edges)) {
          throw new Error('Topology must contain an edges array')
        }

        // Validate node structure
        for (const node of topology.nodes) {
          if (!node.id || !node.type || !['router', 'computer'].includes(node.type)) {
            throw new Error('Invalid node structure in topology file')
          }
        }

        // Validate edge structure
        for (const edge of topology.edges) {
          if (!edge.id || !edge.source || !edge.target) {
            throw new Error('Invalid edge structure in topology file')
          }
        }

        setNodes(topology.nodes || [])
        setEdges(topology.edges || [])
        setSource(topology.source || null)
        setDestinations(topology.destinations || [])
        
        showError('Topology loaded successfully!', 'success')
      } catch (error) {
        showError(`Error loading topology: ${error.message}`, 'error')
        console.error(error)
      }
    }
    
    reader.onerror = () => {
      showError('Error reading file. Please try again.', 'error')
    }
    
    reader.readAsText(file)
    
    // Reset file input
    event.target.value = ''
  }

  const startTraining = async () => {
    // Check for input validation errors first
    const hasInputErrors = Object.values(inputErrors).some(error => error !== null && error !== undefined)
    if (hasInputErrors) {
      const errorMessages = Object.entries(inputErrors)
        .filter(([_, error]) => error)
        .map(([field, error]) => `${field}: ${error}`)
        .join('\n')
      showError(`Please fix the following input errors:\n\n${errorMessages}`, 'error')
      return
    }

    // Validate that all required inputs have values
    if (episodes === '' || episodes === null || episodes === undefined) {
      showError('Episodes field is required', 'error')
      return
    }
    if (learningRate === '' || learningRate === null || learningRate === undefined) {
      showError('Learning Rate field is required', 'error')
      return
    }
    if (gamma === '' || gamma === null || gamma === undefined) {
      showError('Discount Factor field is required', 'error')
      return
    }
    if (epsilon === '' || epsilon === null || epsilon === undefined) {
      showError('Initial Epsilon field is required', 'error')
      return
    }

    // Validate topology
    const topologyValidation = validateTopology(nodes, edges, source, destinations)
    
    if (!topologyValidation.isValid) {
      const errorMessage = topologyValidation.errors.join('\n\n')
      showError(errorMessage, 'error')
      return
    }

    // Show warnings if any
    if (topologyValidation.warnings.length > 0) {
      const warningMessage = topologyValidation.warnings.join('\n\n')
      showError(warningMessage, 'warning')
    }

    // Validate training parameters
    const paramValidation = validateTrainingParameters(episodes, learningRate, gamma, epsilon)
    
    if (!paramValidation.isValid) {
      const errorMessage = paramValidation.errors.join('\n\n')
      showError(errorMessage, 'error')
      return
    }

    // Show parameter warnings if any
    if (paramValidation.warnings.length > 0) {
      const warningMessage = paramValidation.warnings.join('\n\n')
      showError(warningMessage, 'warning')
    }

    try {
      // First, load the topology to get a topology_id
      const loadResponse = await fetch('/api/topology/load', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nodes: nodes,
          edges: edges,
          source: source,
          destinations: destinations
        })
      })

      if (!loadResponse.ok) {
        throw new Error(`HTTP ${loadResponse.status}: ${loadResponse.statusText}`)
      }

      const loadData = await loadResponse.json()
      if (loadData.status !== 'success') {
        throw new Error(loadData.message || 'Failed to load topology')
      }

      const topologyId = loadData.topology_id

      // Now start training with the topology_id
      const response = await fetch('/api/training/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topology_id: topologyId,
          episodes: episodes,
          hyperparameters: {
            learning_rate: learningRate,
            gamma: gamma,
            epsilon: epsilon
          }
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      const data = await response.json()
      if (data.status === 'training_started') {
        setSessionId(data.session_id)
        setIsTraining(true)
        pollMetrics(data.session_id)
        showError('Training started successfully!', 'success')
      } else {
        throw new Error(data.message || 'Failed to start training')
      }
    } catch (error) {
      showError(`Error starting training: ${error.message}`, 'error')
      console.error(error)
    }
  }

  const stopTraining = async () => {
    if (!sessionId) return

    try {
      const response = await fetch(`/api/training/stop/${sessionId}`, {
        method: 'POST'
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      setIsTraining(false)
      showError('Training stopped successfully.', 'info')
    } catch (error) {
      showError(`Error stopping training: ${error.message}`, 'error')
      console.error('Error stopping training:', error)
    }
  }

  const pollMetrics = (sid) => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`/api/training/metrics/${sid}`)
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`)
        }
        
        const data = await response.json()
        
        if (data.status === 'success' && data.metrics) {
          const metrics = data.metrics
          
          // Check if training is complete
          if (metrics.episode >= metrics.total_episodes || metrics.status === 'completed') {
            clearInterval(interval)
            setIsTraining(false)
            showError('Training completed successfully!', 'success')
          }
          
          setMetrics(metrics)
        } else if (data.status === 'error') {
          showError(`Training error: ${data.message}`, 'error')
          clearInterval(interval)
          setIsTraining(false)
        }
      } catch (error) {
        showError(`Error fetching training metrics: ${error.message}`, 'error')
        clearInterval(interval)
        setIsTraining(false)
      }
    }, 500)
  }

  const executePolicy = async () => {
    if (!sessionId) {
      showError('Please train the agent first before executing the policy.', 'error')
      return
    }

    // Validate topology before execution
    const topologyValidation = validateTopology(nodes, edges, source, destinations)
    if (!topologyValidation.isValid) {
      const errorMessage = topologyValidation.errors.join('\n\n')
      showError(`Cannot execute policy: ${errorMessage}`, 'error')
      return
    }

    try {
      // Clear any previous animation
      if (canvasAnimationRef.current) {
        canvasAnimationRef.current.clearAnimation()
      }

      const response = await fetch(`/api/policy/execute/${sessionId}`, {
        method: 'POST'
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      
      if (data.status === 'success' && data.path) {
        console.log('Policy execution result:', data)
        
        // Animate the path on canvas
        if (canvasAnimationRef.current) {
          canvasAnimationRef.current.animatePath(data.path, {
            total_reward: data.total_reward,
            steps: data.steps,
            success: data.success
          })
        }
        
        if (data.success) {
          showError('Policy executed successfully! Watch the animation on the canvas.', 'success')
        } else {
          showError('Policy execution completed but did not reach all destinations. Check the animation for details.', 'warning')
        }
      } else {
        throw new Error(data.message || 'Policy execution failed')
      }
    } catch (error) {
      showError(`Error executing policy: ${error.message}`, 'error')
      console.error(error)
    }
  }

  return (
    <div className="control-panel">
      <h2>Control Panel</h2>
      
      <div className="control-section">
        <h3>Topology</h3>
        <div className="button-group">
          <button onClick={saveTopology} disabled={nodes.length === 0}>
            Save Topology
          </button>
          <div className="file-input-wrapper">
            <button onClick={() => fileInputRef.current?.click()}>
              Load Topology
            </button>
            <input 
              ref={fileInputRef}
              type="file" 
              accept=".json"
              onChange={loadTopology}
            />
          </div>
        </div>
        <div className="status-info">
          Nodes: {nodes.length} | Edges: {edges.length}
          <br />
          Source: {source || 'Not set'}
          <br />
          Destinations: {destinations.length > 0 ? destinations.length : 'Not set'}
          {destinations.length > 1 && ' (multi-destination)'}
        </div>
      </div>

      <div className="control-section">
        <h3>Training Parameters</h3>
        <div className="hyperparameters">
          <div className="input-group">
            <label>Episodes</label>
            <input 
              type="number" 
              value={episodes}
              onChange={handleEpisodesChange}
              disabled={isTraining}
              className={inputErrors.episodes ? 'error' : ''}
              min="1"
              max="100000"
            />
            {inputErrors.episodes && (
              <div className="input-error">{inputErrors.episodes}</div>
            )}
          </div>
          <div className="input-group">
            <label>Learning Rate (α)</label>
            <input 
              type="number" 
              step="0.01"
              value={learningRate}
              onChange={handleLearningRateChange}
              disabled={isTraining}
              className={inputErrors.learningRate ? 'error' : ''}
              min="0.001"
              max="1"
            />
            {inputErrors.learningRate && (
              <div className="input-error">{inputErrors.learningRate}</div>
            )}
          </div>
          <div className="input-group">
            <label>Discount Factor (γ)</label>
            <input 
              type="number" 
              step="0.01"
              value={gamma}
              onChange={handleGammaChange}
              disabled={isTraining}
              className={inputErrors.gamma ? 'error' : ''}
              min="0"
              max="1"
            />
            {inputErrors.gamma && (
              <div className="input-error">{inputErrors.gamma}</div>
            )}
          </div>
          <div className="input-group">
            <label>Initial Epsilon (ε)</label>
            <input 
              type="number" 
              step="0.1"
              value={epsilon}
              onChange={handleEpsilonChange}
              disabled={isTraining}
              className={inputErrors.epsilon ? 'error' : ''}
              min="0"
              max="1"
            />
            {inputErrors.epsilon && (
              <div className="input-error">{inputErrors.epsilon}</div>
            )}
          </div>
        </div>
      </div>

      <div className="control-section">
        <h3>Training Control</h3>
        <div className="button-group">
          {!isTraining ? (
            <button 
              className="primary"
              onClick={startTraining}
              disabled={!source || destinations.length === 0}
            >
              Start Training
            </button>
          ) : (
            <button 
              className="danger"
              onClick={stopTraining}
            >
              Stop Training
            </button>
          )}
          <button 
            className="success"
            onClick={executePolicy}
            disabled={!sessionId || isTraining}
          >
            Execute Policy
          </button>
        </div>
      </div>
    </div>
  )
}

export default ControlPanel
