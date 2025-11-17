/**
 * Validates network topology and provides detailed error/warning messages
 */

export function validateTopology(nodes, edges, source, destinations) {
  const errors = []
  const warnings = []

  // Basic validation
  if (nodes.length === 0) {
    errors.push('No nodes in the topology. Please add at least one node.')
    return { errors, warnings, isValid: false }
  }

  if (!source) {
    errors.push('No source node selected. Please select a computer node as the source.')
  }

  if (destinations.length === 0) {
    errors.push('No destination nodes selected. Please select at least one computer node as destination.')
  }

  // Validate source node exists and is a computer
  if (source) {
    const sourceNode = nodes.find(n => n.id === source)
    if (!sourceNode) {
      errors.push('Selected source node does not exist in the topology.')
    } else if (sourceNode.type !== 'computer') {
      errors.push('Source node must be a computer, not a router.')
    }
  }

  // Validate destination nodes exist and are computers
  for (const destId of destinations) {
    const destNode = nodes.find(n => n.id === destId)
    if (!destNode) {
      errors.push(`Destination node ${destId} does not exist in the topology.`)
    } else if (destNode.type !== 'computer') {
      errors.push(`Destination node ${destNode.label || destId} must be a computer, not a router.`)
    }
  }

  // Check for isolated nodes (nodes with no connections)
  const connectedNodes = new Set()
  edges.forEach(edge => {
    connectedNodes.add(edge.source)
    connectedNodes.add(edge.target)
  })

  const isolatedNodes = nodes.filter(node => !connectedNodes.has(node.id))
  if (isolatedNodes.length > 0) {
    const isolatedLabels = isolatedNodes.map(n => n.label || n.id).join(', ')
    warnings.push(`Isolated nodes detected: ${isolatedLabels}. These nodes are not connected to the network.`)
  }

  // Check connectivity between source and destinations
  if (source && destinations.length > 0 && edges.length > 0) {
    const connectivity = checkConnectivity(nodes, edges, source, destinations)
    
    if (connectivity.unreachableDestinations.length > 0) {
      const unreachableLabels = connectivity.unreachableDestinations
        .map(id => {
          const node = nodes.find(n => n.id === id)
          return node ? (node.label || id) : id
        })
        .join(', ')
      
      errors.push(`Unreachable destinations: ${unreachableLabels}. No path exists from source to these destinations.`)
    }

    if (connectivity.disconnectedComponents > 1) {
      warnings.push(`Network has ${connectivity.disconnectedComponents} disconnected components. Some nodes may be unreachable.`)
    }
  }

  // Check for minimum network requirements
  if (nodes.length === 1) {
    if (source && destinations.includes(source)) {
      warnings.push('Source and destination are the same node. Training will complete immediately.')
    }
  }

  if (edges.length === 0 && nodes.length > 1) {
    errors.push('No connections between nodes. Please add edges to connect the network.')
  }

  // Performance warnings
  if (nodes.length > 50) {
    warnings.push('Large network detected (50+ nodes). Training may be slow and require more episodes.')
  }

  if (destinations.length > 10) {
    warnings.push('Many destinations selected (10+). Multi-destination routing may require longer training.')
  }

  return {
    errors,
    warnings,
    isValid: errors.length === 0
  }
}

/**
 * Check connectivity between source and destinations using BFS
 */
function checkConnectivity(nodes, edges, source, destinations) {
  // Build adjacency list
  const adjacencyList = new Map()
  nodes.forEach(node => {
    adjacencyList.set(node.id, [])
  })

  edges.forEach(edge => {
    adjacencyList.get(edge.source)?.push(edge.target)
    adjacencyList.get(edge.target)?.push(edge.source)
  })

  // BFS to find all reachable nodes from source
  const reachable = new Set()
  const queue = [source]
  reachable.add(source)

  while (queue.length > 0) {
    const current = queue.shift()
    const neighbors = adjacencyList.get(current) || []
    
    for (const neighbor of neighbors) {
      if (!reachable.has(neighbor)) {
        reachable.add(neighbor)
        queue.push(neighbor)
      }
    }
  }

  // Check which destinations are unreachable
  const unreachableDestinations = destinations.filter(dest => !reachable.has(dest))

  // Count disconnected components
  const visited = new Set()
  let disconnectedComponents = 0

  for (const node of nodes) {
    if (!visited.has(node.id)) {
      // Start new component
      disconnectedComponents++
      const componentQueue = [node.id]
      visited.add(node.id)

      while (componentQueue.length > 0) {
        const current = componentQueue.shift()
        const neighbors = adjacencyList.get(current) || []
        
        for (const neighbor of neighbors) {
          if (!visited.has(neighbor)) {
            visited.add(neighbor)
            componentQueue.push(neighbor)
          }
        }
      }
    }
  }

  return {
    unreachableDestinations,
    disconnectedComponents,
    reachableNodes: Array.from(reachable)
  }
}

/**
 * Validate training parameters
 */
export function validateTrainingParameters(episodes, learningRate, gamma, epsilon) {
  const errors = []
  const warnings = []

  // Episodes validation
  if (!episodes || episodes <= 0) {
    errors.push('Episodes must be a positive number.')
  } else if (episodes < 100) {
    warnings.push('Low episode count (< 100). The agent may not learn effectively.')
  } else if (episodes > 10000) {
    warnings.push('High episode count (> 10,000). Training may take a very long time.')
  }

  // Learning rate validation
  if (learningRate === undefined || learningRate === null || isNaN(learningRate)) {
    errors.push('Learning rate must be a valid number.')
  } else if (learningRate <= 0 || learningRate > 1) {
    errors.push('Learning rate must be between 0 and 1.')
  } else if (learningRate < 0.01) {
    warnings.push('Very low learning rate (< 0.01). Learning may be very slow.')
  } else if (learningRate > 0.5) {
    warnings.push('High learning rate (> 0.5). Learning may be unstable.')
  }

  // Gamma validation
  if (gamma === undefined || gamma === null || isNaN(gamma)) {
    errors.push('Discount factor (gamma) must be a valid number.')
  } else if (gamma < 0 || gamma > 1) {
    errors.push('Discount factor (gamma) must be between 0 and 1.')
  } else if (gamma < 0.8) {
    warnings.push('Low discount factor (< 0.8). Agent may focus too much on immediate rewards.')
  }

  // Epsilon validation
  if (epsilon === undefined || epsilon === null || isNaN(epsilon)) {
    errors.push('Initial epsilon must be a valid number.')
  } else if (epsilon < 0 || epsilon > 1) {
    errors.push('Initial epsilon must be between 0 and 1.')
  } else if (epsilon < 0.5) {
    warnings.push('Low initial epsilon (< 0.5). Agent may not explore enough initially.')
  }

  return {
    errors,
    warnings,
    isValid: errors.length === 0
  }
}