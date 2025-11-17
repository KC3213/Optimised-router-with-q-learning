import { useEffect, useRef, useState, useImperativeHandle } from 'react'
import { Network } from 'vis-network/standalone'
import './TopologyCanvas.css'

function TopologyCanvas({ nodes, edges, source, destinations, setNodes, setEdges, setSource, setDestinations, canvasAnimationRef, showError }) {
  const containerRef = useRef(null)
  const networkRef = useRef(null)
  const [selectedNode, setSelectedNode] = useState(null)
  const [editMode, setEditMode] = useState(null) // 'add-router', 'add-computer', 'add-edge', null
  const [firstNodeForEdge, setFirstNodeForEdge] = useState(null)
  const [animationState, setAnimationState] = useState(null) // { path, currentIndex, metrics, visitedDestinations }

  useEffect(() => {
    if (!containerRef.current) return

    // Configure vis-network data
    const visNodes = nodes.map(node => {
      let color = {
        background: '#2196F3',  // Bright blue for routers
        border: '#1976D2',
        highlight: {
          background: '#42A5F5',
          border: '#1565C0'
        }
      }
      let shape = 'circle' // Circle for routers
      let icon = '🔄' // Router icon
      
      if (node.type === 'computer') {
        shape = 'box' // Square for computers
        color = {
          background: '#FF9800',  // Bright orange for computers
          border: '#F57C00',
          highlight: {
            background: '#FFB74D',
            border: '#E65100'
          }
        }
        icon = '💻' // Computer icon
      }
      
      if (node.id === source) {
        color = {
          background: '#4CAF50',  // Green for source
          border: '#388E3C',
          highlight: {
            background: '#66BB6A',
            border: '#2E7D32'
          }
        }
        icon = '🚀' // Source icon
      } else if (destinations.includes(node.id)) {
        color = {
          background: '#F44336',  // Red for destinations
          border: '#D32F2F',
          highlight: {
            background: '#EF5350',
            border: '#C62828'
          }
        }
        icon = '🎯' // Destination icon
      }
      
      // Don't set x,y - let vis-network auto-layout the nodes
      // This ensures they're always visible
      return {
        id: node.id,
        label: `${icon}\n${node.label || node.id}`,  // Icon + label
        shape: shape,
        color: color,
        font: {
          size: 16,
          color: '#FFFFFF',  // White text
          face: 'Arial',
          bold: true
        }
      }
    })

    const visEdges = edges.map(edge => ({
      id: edge.id,
      from: edge.source,
      to: edge.target,
      width: 2
    }))

    const data = {
      nodes: visNodes,
      edges: visEdges
    }

    const options = {
      nodes: {
        size: 40,  // Much bigger!
        font: {
          size: 16,
          color: '#000',
          face: 'Arial',
          bold: {
            color: '#000'
          }
        },
        borderWidth: 3,
        borderWidthSelected: 5,
        shadow: {
          enabled: true,
          color: 'rgba(0,0,0,0.3)',
          size: 10,
          x: 2,
          y: 2
        }
      },
      edges: {
        width: 3,  // Thicker edges
        color: { 
          color: '#666666', 
          highlight: '#2196F3',
          hover: '#2196F3'
        },
        smooth: {
          type: 'continuous',
          roundness: 0.5
        },
        shadow: {
          enabled: true,
          color: 'rgba(0,0,0,0.2)',
          size: 5,
          x: 1,
          y: 1
        }
      },
      physics: {
        enabled: true,
        stabilization: {
          enabled: true,
          iterations: 100
        },
        barnesHut: {
          gravitationalConstant: -2000,
          centralGravity: 0.3,
          springLength: 95,
          springConstant: 0.04,
          damping: 0.09
        }
      },
      interaction: {
        hover: true,
        selectConnectedEdges: false,
        dragNodes: true,
        dragView: true,
        zoomView: true
      },
      manipulation: {
        enabled: false
      }
    }

    // Create network
    console.log('Creating vis-network with data:', data) // Debug
    console.log('Container element:', containerRef.current) // Debug
    const network = new Network(containerRef.current, data, options)
    networkRef.current = network
    console.log('Network created:', network) // Debug
    console.log('Network has', network.body.data.nodes.length, 'nodes') // Debug

    // Handle node selection
    network.on('selectNode', (params) => {
      if (params.nodes.length > 0) {
        const nodeId = params.nodes[0]
        setSelectedNode(nodeId)
      }
    })

    network.on('deselectNode', () => {
      setSelectedNode(null)
    })

    // Handle canvas click for adding nodes
    network.on('click', (params) => {
      console.log('Network clicked:', params) // Debug log
      console.log('Edit mode:', editMode) // Debug log
      console.log('Pointer position:', params.pointer) // Debug log
      
      if (editMode === 'add-router' || editMode === 'add-computer') {
        if (params.nodes.length === 0) { // Clicked on empty space
          console.log('Adding node (physics will place it automatically)') // Debug log
          addNode(editMode === 'add-router' ? 'router' : 'computer')
          setEditMode(null)
        } else {
          console.log('Clicked on existing node, not adding') // Debug log
        }
      } else if (editMode === 'add-edge') {
        if (params.nodes.length > 0) {
          const clickedNodeId = params.nodes[0]
          if (!firstNodeForEdge) {
            setFirstNodeForEdge(clickedNodeId)
          } else {
            if (firstNodeForEdge !== clickedNodeId) {
              addEdge(firstNodeForEdge, clickedNodeId)
            }
            setFirstNodeForEdge(null)
            setEditMode(null)
          }
        }
      } else {
        console.log('No edit mode active') // Debug log
      }
    })

    // Handle right-click for deletion
    network.on('oncontext', (params) => {
      params.event.preventDefault()
      if (params.nodes.length > 0) {
        deleteNode(params.nodes[0])
      } else if (params.edges.length > 0) {
        deleteEdge(params.edges[0])
      }
    })

    // Fit view after physics stabilization
    if (nodes.length > 0) {
      network.once('stabilizationIterationsDone', () => {
        network.fit({
          animation: {
            duration: 500,
            easingFunction: 'easeInOutQuad'
          }
        })
      })
    }

    // Cleanup
    return () => {
      if (networkRef.current) {
        networkRef.current.destroy()
        networkRef.current = null
      }
    }
  }, [nodes, edges, source, destinations, editMode, firstNodeForEdge])

  // Expose animation function to parent via ref
  useImperativeHandle(canvasAnimationRef, () => ({
    animatePath: (path, metrics) => {
      if (!networkRef.current || !path || path.length === 0) return
      
      setAnimationState({
        path: path,
        currentIndex: 0,
        metrics: metrics,
        visitedDestinations: []
      })
    },
    clearAnimation: () => {
      setAnimationState(null)
      // Reset all node colors
      if (networkRef.current) {
        const network = networkRef.current
        nodes.forEach(node => {
          let color = '#97C2FC'
          let shape = 'dot'
          
          if (node.type === 'computer') {
            shape = 'box'
            color = '#FFA500'
          }
          
          if (node.id === source) {
            color = '#4CAF50'
          } else if (destinations.includes(node.id)) {
            color = '#F44336'
          }
          
          network.body.data.nodes.update({
            id: node.id,
            color: color
          })
        })
        
        // Reset all edges
        edges.forEach(edge => {
          network.body.data.edges.update({
            id: edge.id,
            color: { color: '#848484' },
            width: 2
          })
        })
      }
    }
  }))

  // Handle path animation
  useEffect(() => {
    if (!animationState || !networkRef.current) return
    
    const { path, currentIndex, metrics, visitedDestinations } = animationState
    
    if (currentIndex >= path.length) {
      // Animation complete
      return
    }
    
    const network = networkRef.current
    const currentNodeId = path[currentIndex]
    
    // Check if current node is a destination that hasn't been marked as visited yet
    const newVisitedDestinations = [...visitedDestinations]
    if (destinations.includes(currentNodeId) && !visitedDestinations.includes(currentNodeId)) {
      newVisitedDestinations.push(currentNodeId)
      
      // Highlight destination as reached (purple)
      network.body.data.nodes.update({
        id: currentNodeId,
        color: '#9C27B0' // Purple for reached destination
      })
    } else {
      // Highlight current node
      network.body.data.nodes.update({
        id: currentNodeId,
        color: '#FF9800' // Orange for current position
      })
    }
    
    // Highlight edge to next node
    if (currentIndex < path.length - 1) {
      const nextNodeId = path[currentIndex + 1]
      
      // Find the edge between current and next node
      const edge = edges.find(e => 
        (e.source === currentNodeId && e.target === nextNodeId) ||
        (e.source === nextNodeId && e.target === currentNodeId)
      )
      
      if (edge) {
        network.body.data.edges.update({
          id: edge.id,
          color: { color: '#4CAF50' }, // Green for path
          width: 4
        })
      }
    }
    
    // Move to next node after delay
    const timer = setTimeout(() => {
      setAnimationState({
        path: path,
        currentIndex: currentIndex + 1,
        metrics: metrics,
        visitedDestinations: newVisitedDestinations
      })
    }, 500) // 500ms delay between steps
    
    return () => clearTimeout(timer)
  }, [animationState, edges, destinations])

  const addNode = (type) => {
    console.log('addNode called with:', { type, currentNodesCount: nodes.length }) // Debug log
    
    // Validate maximum number of nodes
    if (nodes.length >= 100) {
      showError('Maximum number of nodes (100) reached. Please remove some nodes before adding new ones.', 'error')
      return
    }

    try {
      const newNode = {
        id: `node-${Date.now()}`,
        type: type,
        label: `${type === 'router' ? 'R' : 'C'}${nodes.length + 1}`
        // No position - let physics place it automatically
      }
      console.log('Creating new node:', newNode) // Debug log
      setNodes([...nodes, newNode])
      
      if (showError) {
        showError(`${type === 'router' ? 'Router' : 'Computer'} node added successfully.`, 'success')
      }
      console.log('Node added successfully') // Debug log
    } catch (error) {
      console.error('Error in addNode:', error) // Debug log
      showError(`Error adding node: ${error.message}`, 'error')
    }
  }

  const deleteNode = (nodeId) => {
    try {
      const nodeToDelete = nodes.find(n => n.id === nodeId)
      if (!nodeToDelete) {
        showError('Node not found. Cannot delete.', 'error')
        return
      }

      // Check if this is the last node
      if (nodes.length === 1) {
        showError('Cannot delete the last node. The topology must have at least one node.', 'error')
        return
      }

      // Count connected edges
      const connectedEdges = edges.filter(e => e.source === nodeId || e.target === nodeId)
      
      setNodes(nodes.filter(n => n.id !== nodeId))
      setEdges(edges.filter(e => e.source !== nodeId && e.target !== nodeId))
      
      // Update source and destinations
      if (source === nodeId) {
        setSource(null)
        showError('Source node deleted. Please select a new source node.', 'warning')
      }
      if (destinations.includes(nodeId)) {
        setDestinations(destinations.filter(d => d !== nodeId))
        showError('Destination node deleted. Please select new destination nodes if needed.', 'warning')
      }
      
      setSelectedNode(null)
      
      if (showError) {
        showError(`Node deleted successfully. ${connectedEdges.length} connection(s) removed.`, 'info')
      }
    } catch (error) {
      showError(`Error deleting node: ${error.message}`, 'error')
    }
  }

  const addEdge = (sourceId, targetId) => {
    try {
      // Validate nodes exist
      const sourceNode = nodes.find(n => n.id === sourceId)
      const targetNode = nodes.find(n => n.id === targetId)
      
      if (!sourceNode || !targetNode) {
        showError('Cannot create connection: One or both nodes do not exist.', 'error')
        return
      }

      // Check if trying to connect node to itself
      if (sourceId === targetId) {
        showError('Cannot connect a node to itself.', 'error')
        return
      }

      // Check if edge already exists
      const exists = edges.some(e => 
        (e.source === sourceId && e.target === targetId) ||
        (e.source === targetId && e.target === sourceId)
      )
      
      if (exists) {
        showError('Connection already exists between these nodes.', 'warning')
        return
      }

      // Check maximum edges per node (prevent overly complex topologies)
      const sourceEdgeCount = edges.filter(e => e.source === sourceId || e.target === sourceId).length
      const targetEdgeCount = edges.filter(e => e.source === targetId || e.target === targetId).length
      
      if (sourceEdgeCount >= 20 || targetEdgeCount >= 20) {
        showError('Maximum connections per node (20) reached. Cannot add more connections to this node.', 'error')
        return
      }

      const newEdge = {
        id: `edge-${Date.now()}`,
        source: sourceId,
        target: targetId
      }
      setEdges([...edges, newEdge])
      
      if (showError) {
        showError(`Connection created between ${sourceNode.label || sourceId} and ${targetNode.label || targetId}.`, 'success')
      }
    } catch (error) {
      showError(`Error creating connection: ${error.message}`, 'error')
    }
  }

  const deleteEdge = (edgeId) => {
    try {
      const edgeToDelete = edges.find(e => e.id === edgeId)
      if (!edgeToDelete) {
        showError('Connection not found. Cannot delete.', 'error')
        return
      }

      setEdges(edges.filter(e => e.id !== edgeId))
      
      if (showError) {
        showError('Connection deleted successfully.', 'info')
      }
    } catch (error) {
      showError(`Error deleting connection: ${error.message}`, 'error')
    }
  }

  const setNodeAsSource = () => {
    if (!selectedNode) {
      showError('Please select a node first.', 'error')
      return
    }
    
    const node = nodes.find(n => n.id === selectedNode)
    if (!node) {
      showError('Selected node not found.', 'error')
      return
    }
    
    if (node.type !== 'computer') {
      showError('Only computer nodes can be set as source. Routers cannot be source nodes.', 'error')
      return
    }
    
    try {
      setSource(selectedNode)
      // Remove from destinations if it was there
      if (destinations.includes(selectedNode)) {
        setDestinations(destinations.filter(d => d !== selectedNode))
        showError(`${node.label || selectedNode} set as source and removed from destinations.`, 'success')
      } else {
        showError(`${node.label || selectedNode} set as source node.`, 'success')
      }
    } catch (error) {
      showError(`Error setting source: ${error.message}`, 'error')
    }
  }

  const toggleNodeAsDestination = () => {
    if (!selectedNode) {
      showError('Please select a node first.', 'error')
      return
    }
    
    const node = nodes.find(n => n.id === selectedNode)
    if (!node) {
      showError('Selected node not found.', 'error')
      return
    }
    
    if (node.type !== 'computer') {
      showError('Only computer nodes can be set as destinations. Routers cannot be destination nodes.', 'error')
      return
    }
    
    try {
      if (destinations.includes(selectedNode)) {
        setDestinations(destinations.filter(d => d !== selectedNode))
        showError(`${node.label || selectedNode} removed from destinations.`, 'info')
      } else {
        // Check maximum destinations limit
        if (destinations.length >= 20) {
          showError('Maximum number of destinations (20) reached. Please remove some destinations first.', 'error')
          return
        }
        
        setDestinations([...destinations, selectedNode])
        // Remove from source if it was there
        if (source === selectedNode) {
          setSource(null)
          showError(`${node.label || selectedNode} set as destination and removed from source.`, 'success')
        } else {
          showError(`${node.label || selectedNode} added to destinations.`, 'success')
        }
      }
    } catch (error) {
      showError(`Error updating destination: ${error.message}`, 'error')
    }
  }

  const resetView = () => {
    if (networkRef.current) {
      networkRef.current.fit({
        animation: {
          duration: 500,
          easingFunction: 'easeInOutQuad'
        }
      })
      if (showError) {
        showError('View reset to show all nodes.', 'info')
      }
    }
  }

  const selectedNodeObj = nodes.find(n => n.id === selectedNode)
  const isSelectedComputer = selectedNodeObj?.type === 'computer'

  return (
    <div className="topology-canvas">
      <div className="toolbar">
        <button 
          className={editMode === 'add-router' ? 'active' : ''}
          onClick={() => setEditMode(editMode === 'add-router' ? null : 'add-router')}
        >
          Add Router
        </button>
        <button 
          className={editMode === 'add-computer' ? 'active' : ''}
          onClick={() => setEditMode(editMode === 'add-computer' ? null : 'add-computer')}
        >
          Add Computer
        </button>
        <button 
          className={editMode === 'add-edge' ? 'active' : ''}
          onClick={() => {
            setEditMode(editMode === 'add-edge' ? null : 'add-edge')
            setFirstNodeForEdge(null)
          }}
        >
          Add Connection
        </button>
        <button 
          onClick={() => {
            if (selectedNode) deleteNode(selectedNode)
          }}
          disabled={!selectedNode}
        >
          Delete Node
        </button>
        <button 
          onClick={resetView}
          disabled={nodes.length === 0}
          title="Reset view to show all nodes"
        >
          Reset View
        </button>
        <div style={{ borderLeft: '1px solid #ddd', margin: '0 0.5rem' }}></div>
        <button 
          onClick={setNodeAsSource}
          disabled={!isSelectedComputer || source === selectedNode}
          className={source === selectedNode ? 'active' : ''}
        >
          Set Source
        </button>
        <button 
          onClick={toggleNodeAsDestination}
          disabled={!isSelectedComputer}
          className={destinations.includes(selectedNode) ? 'active' : ''}
        >
          {destinations.includes(selectedNode) ? 'Unset Destination' : 'Set Destination'}
        </button>
      </div>
      <div ref={containerRef} className="network-canvas"></div>
      {editMode && (
        <div className="mode-indicator">
          {editMode === 'add-router' && 'Click on canvas to add router'}
          {editMode === 'add-computer' && 'Click on canvas to add computer'}
          {editMode === 'add-edge' && (firstNodeForEdge ? 'Click second node to connect' : 'Click first node')}
        </div>
      )}
      {animationState && animationState.currentIndex < animationState.path.length && (
        <div className="animation-indicator">
          <div className="animation-progress">
            Animating path: Step {animationState.currentIndex + 1} / {animationState.path.length}
          </div>
          {animationState.visitedDestinations && animationState.visitedDestinations.length > 0 && (
            <div className="animation-destinations">
              Destinations reached: {animationState.visitedDestinations.length} / {destinations.length}
            </div>
          )}
          {animationState.metrics && (
            <div className="animation-metrics">
              Hops: {animationState.metrics.steps} | 
              Reward: {animationState.metrics.total_reward?.toFixed(2)} | 
              Success: {animationState.metrics.success ? 'Yes' : 'No'}
            </div>
          )}
        </div>
      )}
      {animationState && animationState.currentIndex >= animationState.path.length && (
        <div className="animation-complete">
          <div className="animation-complete-title">Path Animation Complete!</div>
          {animationState.visitedDestinations && (
            <div className="animation-destinations-summary">
              Destinations reached: {animationState.visitedDestinations.length} / {destinations.length}
              {animationState.visitedDestinations.length === destinations.length && ' ✓ All destinations!'}
            </div>
          )}
          {animationState.metrics && (
            <div className="animation-metrics">
              Total Hops: {animationState.metrics.steps} | 
              Total Reward: {animationState.metrics.total_reward?.toFixed(2)} | 
              Success: {animationState.metrics.success ? 'Yes' : 'No'}
            </div>
          )}
          <button 
            className="clear-animation-btn"
            onClick={() => canvasAnimationRef.current?.clearAnimation()}
          >
            Clear Animation
          </button>
        </div>
      )}
    </div>
  )
}

export default TopologyCanvas
