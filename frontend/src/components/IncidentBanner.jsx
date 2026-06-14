function IncidentBanner({ round }) {
  return (
    <div className="bg-red-950/30 border border-red-800/50 rounded-xl p-4">
      <div className="flex items-start gap-3">
        <div className="flex-shrink-0 w-10 h-10 bg-red-900/50 rounded-lg flex items-center justify-center">
          <span className="text-xl">🔥</span>
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <h3 className="font-semibold text-red-200">Active Incident</h3>
            <span className="px-2 py-0.5 bg-red-900/60 text-red-300 text-xs rounded-full font-medium">
              SEV-1
            </span>
          </div>
          <p className="text-sm text-red-300/80 mt-1">
            payments-service error rate at 23.5% — Circuit breaker OPEN — All payment processing halted
          </p>
          <div className="flex items-center gap-4 mt-2 text-xs text-red-400/60">
            <span>Service: payments-service</span>
            <span>Started: 14:36 UTC</span>
            <span>Impact: Revenue-blocking</span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default IncidentBanner
