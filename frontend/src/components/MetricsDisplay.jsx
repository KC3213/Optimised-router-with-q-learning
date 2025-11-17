import { useEffect, useRef, useState } from 'react'
import { Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import './MetricsDisplay.css'

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

function MetricsDisplay({ metrics, isTraining }) {
  const [rewardHistory, setRewardHistory] = useState([])
  const [episodeHistory, setEpisodeHistory] = useState([])
  const maxDataPoints = 100 // Keep last 100 episodes

  useEffect(() => {
    if (metrics.episode > 0 && metrics.cumulative_reward !== undefined) {
      setRewardHistory(prev => {
        const newHistory = [...prev, metrics.cumulative_reward]
        return newHistory.slice(-maxDataPoints)
      })
      setEpisodeHistory(prev => {
        const newHistory = [...prev, metrics.episode]
        return newHistory.slice(-maxDataPoints)
      })
    }
  }, [metrics.episode, metrics.cumulative_reward])

  // Reset history when training starts fresh
  useEffect(() => {
    if (metrics.episode === 0 || metrics.episode === 1) {
      setRewardHistory([])
      setEpisodeHistory([])
    }
  }, [metrics.episode])

  const chartData = {
    labels: episodeHistory,
    datasets: [
      {
        label: 'Cumulative Reward',
        data: rewardHistory,
        borderColor: 'rgb(33, 150, 243)',
        backgroundColor: 'rgba(33, 150, 243, 0.1)',
        tension: 0.3,
        pointRadius: 0,
        borderWidth: 2
      }
    ]
  }

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false
      },
      title: {
        display: true,
        text: 'Reward per Episode',
        font: {
          size: 14
        }
      }
    },
    scales: {
      x: {
        title: {
          display: true,
          text: 'Episode'
        },
        ticks: {
          maxTicksLimit: 10
        }
      },
      y: {
        title: {
          display: true,
          text: 'Reward'
        }
      }
    },
    animation: {
      duration: 0
    }
  }

  return (
    <div className="metrics-display">
      <h2>Training Metrics</h2>
      
      {isTraining && (
        <div className="training-indicator">
          <div className="spinner"></div>
          <span>Training in progress...</span>
        </div>
      )}

      <div className="metrics-grid">
        <div className="metric-item">
          <div className="metric-label">Episode</div>
          <div className="metric-value">
            {metrics.episode} / {metrics.total_episodes}
          </div>
        </div>

        <div className="metric-item">
          <div className="metric-label">Epsilon (ε)</div>
          <div className="metric-value">
            {metrics.epsilon?.toFixed(3) || '1.000'}
          </div>
        </div>

        <div className="metric-item">
          <div className="metric-label">Cumulative Reward</div>
          <div className="metric-value">
            {metrics.cumulative_reward?.toFixed(2) || '0.00'}
          </div>
        </div>

        <div className="metric-item">
          <div className="metric-label">Avg Reward (100 ep)</div>
          <div className="metric-value">
            {metrics.avg_reward?.toFixed(2) || '0.00'}
          </div>
        </div>

        <div className="metric-item">
          <div className="metric-label">Avg Path Length</div>
          <div className="metric-value">
            {metrics.avg_path_length?.toFixed(2) || '0.00'}
          </div>
        </div>

        <div className="metric-item">
          <div className="metric-label">Success Rate</div>
          <div className="metric-value">
            {metrics.success_rate?.toFixed(1) || '0.0'}%
          </div>
        </div>

        <div className="metric-item">
          <div className="metric-label">Q-Table Size</div>
          <div className="metric-value">
            {metrics.q_table_size || 0}
          </div>
        </div>
      </div>

      {rewardHistory.length > 0 && (
        <div className="chart-container">
          <Line data={chartData} options={chartOptions} />
        </div>
      )}
    </div>
  )
}

export default MetricsDisplay
