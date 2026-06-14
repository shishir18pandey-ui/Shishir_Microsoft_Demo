import { useState, useEffect, useRef, useCallback } from 'react'
import AgentCard from './components/AgentCard'
import ResolutionPanel from './components/ResolutionPanel'
import IncidentBanner from './components/IncidentBanner'
import Timeline from './components/Timeline'

const AGENTS = [
  { id: 'deploy_agent', name: 'Deploy Agent', icon: '🚀', description: 'Investigating recent deployments...' },
  { id: 'logs_agent', name: 'Logs Agent', icon: '📋', description: 'Searching error patterns...' },
  { id: 'metrics_agent', name: 'Metrics Agent', icon: '📊', description: 'Analyzing metric anomalies...' },
  { id: 'dependency_agent', name: 'Dependency Agent', icon: '🔗', description: 'Checking upstream health...' },
  { id: 'history_agent', name: 'History Agent', icon: '📚', description: 'Searching past incidents...' },
]

function App() {
  const [status, setStatus] = useState('idle') // idle | investigating | complete
  const [agentStates, setAgentStates] = useState({})
  const [events, setEvents] = useState([])
  const [resolution, setResolution] = useState(null)
  const [currentRound, setCurrentRound] = useState(0)
  const wsRef = useRef(null)

  const connectWebSocket = useCallback(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws`
    const ws = new WebSocket(wsUrl)

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      handleEvent(data)
    }

    ws.onclose = () => {
      setTimeout(connectWebSocket, 2000)
    }

    wsRef.current = ws
  }, [])

  useEffect(() => {
    connectWebSocket()
    return () => wsRef.current?.close()
  }, [connectWebSocket])

  const handleEvent = (event) => {
    setEvents(prev => [...prev, event])

    switch (event.type) {
      case 'investigation_started':
        setStatus('investigating')
        setResolution(null)
        setAgentStates({})
        setCurrentRound(1)
        break

      case 'round_started':
        setCurrentRound(event.round)
        break

      case 'agent_started':
        setAgentStates(prev => ({
          ...prev,
          [event.agent]: { status: 'running', startTime: event.timestamp }
        }))
        break

      case 'agent_complete':
        setAgentStates(prev => ({
          ...prev,
          [event.agent]: {
            status: 'complete',
            suspicion: event.suspicion_level,
            summary: event.summary,
            endTime: event.timestamp,
          }
        }))
        break

      case 'agent_error':
        setAgentStates(prev => ({
          ...prev,
          [event.agent]: { status: 'error', error: event.error }
        }))
        break

      case 'synthesis_started':
        break

      case 'investigation_complete':
        setStatus('complete')
        setResolution(event.resolution)
        break
    }
  }

  const triggerInvestigation = async () => {
    setStatus('investigating')
    setEvents([])
    setAgentStates({})
    setResolution(null)
    setCurrentRound(1)

    try {
      const response = await fetch('/api/investigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),
      })
      const data = await response.json()
      if (!resolution) {
        setResolution(data.resolution)
        setStatus('complete')
      }
    } catch (err) {
      console.error('Investigation failed:', err)
      setStatus('idle')
    }
  }

  return (
    <div className="min-h-screen bg-gray-950 p-6">
      {/* Header */}
      <header className="max-w-7xl mx-auto mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white tracking-tight">
              Incident Response Agent Swarm
            </h1>
            <p className="text-gray-400 mt-1">
              Parallel AI agents investigating incidents in real-time
            </p>
          </div>
          <button
            onClick={triggerInvestigation}
            disabled={status === 'investigating'}
            className={`px-6 py-3 rounded-lg font-semibold text-sm transition-all ${
              status === 'investigating'
                ? 'bg-gray-700 text-gray-400 cursor-not-allowed'
                : 'bg-red-600 hover:bg-red-500 text-white shadow-lg shadow-red-600/20 hover:shadow-red-500/30'
            }`}
          >
            {status === 'investigating' ? (
              <span className="flex items-center gap-2">
                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Investigating...
              </span>
            ) : (
              '🚨 Trigger Incident'
            )}
          </button>
        </div>
      </header>

      {/* Incident Banner */}
      {status !== 'idle' && (
        <div className="max-w-7xl mx-auto mb-6 animate-fade-in">
          <IncidentBanner round={currentRound} />
        </div>
      )}

      {/* Agent Grid */}
      {status !== 'idle' && (
        <div className="max-w-7xl mx-auto mb-8 animate-fade-in">
          <div className="flex items-center gap-2 mb-4">
            <h2 className="text-lg font-semibold text-gray-200">Agent Swarm</h2>
            {currentRound > 0 && (
              <span className="px-2 py-0.5 bg-blue-900/50 text-blue-300 text-xs rounded-full font-medium">
                Round {currentRound}
              </span>
            )}
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
            {AGENTS.map(agent => (
              <AgentCard
                key={agent.id}
                agent={agent}
                state={agentStates[agent.id] || { status: 'waiting' }}
              />
            ))}
          </div>
        </div>
      )}

      {/* Resolution Panel */}
      {resolution && (
        <div className="max-w-7xl mx-auto mb-8 animate-fade-in">
          <ResolutionPanel resolution={resolution} />
        </div>
      )}

      {/* Timeline */}
      {events.length > 0 && (
        <div className="max-w-7xl mx-auto animate-fade-in">
          <Timeline events={events} />
        </div>
      )}
    </div>
  )
}

export default App
