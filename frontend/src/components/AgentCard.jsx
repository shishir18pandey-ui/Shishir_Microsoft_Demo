function AgentCard({ agent, state }) {
  const statusColors = {
    waiting: 'border-gray-700 bg-gray-900/50',
    running: 'border-blue-500 bg-blue-950/30 animate-pulse-fast',
    complete: 'border-green-500 bg-green-950/20',
    error: 'border-red-500 bg-red-950/20',
  }

  const statusIcons = {
    waiting: '⏳',
    running: '⚡',
    complete: '✅',
    error: '❌',
  }

  const suspicionColor = (level) => {
    if (level >= 0.8) return 'text-red-400'
    if (level >= 0.5) return 'text-yellow-400'
    return 'text-green-400'
  }

  return (
    <div className={`relative rounded-xl border-2 p-4 transition-all duration-500 ${statusColors[state.status]}`}>
      {/* Glow effect when running */}
      {state.status === 'running' && (
        <div className="absolute inset-0 rounded-xl border-2 border-blue-400 animate-glow opacity-30" />
      )}

      <div className="relative z-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-2">
          <span className="text-2xl">{agent.icon}</span>
          <span className="text-sm">{statusIcons[state.status]}</span>
        </div>

        {/* Name */}
        <h3 className="font-semibold text-sm text-white mb-1">{agent.name}</h3>

        {/* Status text */}
        <p className="text-xs text-gray-400 mb-2">
          {state.status === 'waiting' && 'Waiting to start...'}
          {state.status === 'running' && agent.description}
          {state.status === 'complete' && 'Analysis complete'}
          {state.status === 'error' && 'Failed'}
        </p>

        {/* Results (when complete) */}
        {state.status === 'complete' && (
          <div className="mt-2 pt-2 border-t border-gray-700/50">
            <div className="flex items-center justify-between mb-1">
              <span className="text-xs text-gray-500">Suspicion</span>
              <span className={`text-sm font-bold ${suspicionColor(state.suspicion)}`}>
                {Math.round((state.suspicion || 0) * 100)}%
              </span>
            </div>
            {/* Suspicion bar */}
            <div className="w-full h-1.5 bg-gray-800 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-1000 ${
                  state.suspicion >= 0.8 ? 'bg-red-500' :
                  state.suspicion >= 0.5 ? 'bg-yellow-500' : 'bg-green-500'
                }`}
                style={{ width: `${(state.suspicion || 0) * 100}%` }}
              />
            </div>
            {state.summary && (
              <p className="text-xs text-gray-300 mt-2 line-clamp-3">{state.summary}</p>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default AgentCard
