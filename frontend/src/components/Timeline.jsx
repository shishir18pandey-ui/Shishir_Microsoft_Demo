function Timeline({ events }) {
  const getEventDisplay = (event) => {
    switch (event.type) {
      case 'investigation_started':
        return { icon: '🚨', text: 'Investigation started', color: 'text-red-400' }
      case 'round_started':
        return { icon: '🔄', text: `Round ${event.round} started${event.reason ? `: ${event.reason}` : ''}`, color: 'text-blue-400' }
      case 'agent_started':
        return { icon: '⚡', text: `${event.agent} started analyzing`, color: 'text-blue-300' }
      case 'agent_complete':
        return { icon: '✅', text: `${event.agent} complete (${Math.round(event.suspicion_level * 100)}% suspicion)`, color: 'text-green-400' }
      case 'agent_error':
        return { icon: '❌', text: `${event.agent} failed: ${event.error}`, color: 'text-red-400' }
      case 'synthesis_started':
        return { icon: '🧠', text: `Orchestrator correlating findings (round ${event.round})`, color: 'text-purple-400' }
      case 'investigation_complete':
        return { icon: '🎯', text: 'Investigation complete — root cause identified', color: 'text-green-300' }
      default:
        return { icon: '•', text: event.type, color: 'text-gray-400' }
    }
  }

  return (
    <div className="bg-gray-900/50 border border-gray-800/50 rounded-xl p-4">
      <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-3">
        Investigation Timeline
      </h3>
      <div className="space-y-1 max-h-64 overflow-y-auto">
        {events.map((event, idx) => {
          const display = getEventDisplay(event)
          return (
            <div key={idx} className="flex items-center gap-2 py-1">
              <span className="text-sm flex-shrink-0">{display.icon}</span>
              <span className={`text-xs ${display.color}`}>{display.text}</span>
              <span className="text-xs text-gray-600 ml-auto flex-shrink-0">
                {new Date(event.timestamp * 1000).toLocaleTimeString()}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default Timeline
