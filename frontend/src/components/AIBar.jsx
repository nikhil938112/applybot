export default function AIBar({ show, message, progress, label = 'AI Engine' }) {
  if (!show) return null
  return (
    <div className="ai-bar fade-in mb-3">
      <div className="flex items-center gap-2 mb-2">
        <div className="w-1.5 h-1.5 rounded-full bg-green pulse-dot flex-shrink-0" />
        <span className="text-xs font-mono text-green uppercase tracking-widest">{label}</span>
      </div>
      <p className="text-xs text-txt2 font-mono leading-relaxed">{message}</p>
      <div className="progress">
        <div className="progress-fill" style={{ width: `${progress}%` }} />
      </div>
    </div>
  )
}
