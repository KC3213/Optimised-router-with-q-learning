import { useState, useEffect } from 'react'
import './ErrorDisplay.css'

function ErrorDisplay({ error, onClose, type = 'error' }) {
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    if (error) {
      setIsVisible(true)
    }
  }, [error])

  const handleClose = () => {
    setIsVisible(false)
    setTimeout(() => {
      if (onClose) onClose()
    }, 300) // Wait for animation to complete
  }

  if (!error) return null

  const getIcon = () => {
    switch (type) {
      case 'warning':
        return '⚠️'
      case 'info':
        return 'ℹ️'
      case 'success':
        return '✅'
      default:
        return '❌'
    }
  }

  const getTypeClass = () => {
    switch (type) {
      case 'warning':
        return 'warning'
      case 'info':
        return 'info'
      case 'success':
        return 'success'
      default:
        return 'error'
    }
  }

  return (
    <div className={`error-overlay ${isVisible ? 'visible' : ''}`}>
      <div className={`error-dialog ${getTypeClass()}`}>
        <div className="error-header">
          <span className="error-icon">{getIcon()}</span>
          <span className="error-title">
            {type === 'warning' ? 'Warning' : 
             type === 'info' ? 'Information' : 
             type === 'success' ? 'Success' : 'Error'}
          </span>
          <button className="error-close" onClick={handleClose}>×</button>
        </div>
        <div className="error-content">
          {typeof error === 'string' ? 
            error.split('\n').map((line, index) => (
              <div key={index} className="error-line">
                {line}
              </div>
            )) : 
            (error.message || 'An unknown error occurred')
          }
        </div>
        <div className="error-actions">
          <button className="error-button" onClick={handleClose}>
            OK
          </button>
        </div>
      </div>
    </div>
  )
}

export default ErrorDisplay