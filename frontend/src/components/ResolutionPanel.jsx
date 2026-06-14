function ResolutionPanel({ resolution }) {
  const confidenceColor = resolution.confidence >= 0.8
    ? 'text-green-400 bg-green-950/30 border-green-800/50'
    : resolution.confidence >= 0.5
    ? 'text-yellow-400 bg-yellow-950/30 border-yellow-800/50'
    : 'text-red-400 bg-red-950/30 border-red-800/50'

  return (
    <div className="bg-gray-900/80 border border-gray-700/50 rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <span>🎯</span> Root Cause Analysis
        </h2>
        <div className={`px-3 py-1 rounded-lg border text-sm font-semibold ${confidenceColor}`}>
          {Math.round(resolution.confidence * 100)}% Confidence
        </div>
      </div>

      {/* Root cause */}
      <div className="mb-6">
        <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-2">
          Root Cause
        </h3>
        <p className="text-gray-100 leading-relaxed">
          {resolution.root_cause}
        </p>
      </div>

      {/* Suggested fix */}
      {resolution.suggested_fix && (
        <div className="mb-6">
          <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-2">
            Suggested Fix
          </h3>
          <div className="bg-emerald-950/20 border border-emerald-800/30 rounded-lg p-3">
            <p className="text-emerald-200 text-sm">
              {resolution.suggested_fix}
            </p>
          </div>
        </div>
      )}

      {/* Evidence trail */}
      {resolution.evidence_trail && resolution.evidence_trail.length > 0 && (
        <div className="mb-4">
          <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-2">
            Evidence Chain
          </h3>
          <div className="space-y-2">
            {resolution.evidence_trail.map((evidence, idx) => (
              <div key={idx} className="flex items-start gap-2">
                <span className="flex-shrink-0 w-5 h-5 bg-blue-900/50 rounded-full flex items-center justify-center text-xs text-blue-300 font-medium mt-0.5">
                  {idx + 1}
                </span>
                <p className="text-sm text-gray-300">{evidence}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Round 2 badge */}
      {resolution.round_2_performed && (
        <div className="mt-4 pt-4 border-t border-gray-700/50">
          <span className="inline-flex items-center gap-1 px-2 py-1 bg-purple-900/30 border border-purple-700/50 rounded text-xs text-purple-300">
            ↻ Round 2 investigation performed for higher confidence
          </span>
        </div>
      )}
    </div>
  )
}

export default ResolutionPanel
