import { useState, useEffect } from 'react'
import { getBotStatus, startBot, stopBot } from '../utils/api'

const NAV = [
  { id: 'profile',  icon: '◈', label: 'My Profile' },
  { id: 'resume',   icon: '⊞', label: 'Resume / CV' },
  { id: 'filters',  icon: '⊙', label: 'Job Filters' },
  { id: 'queue',    icon: '⊟', label: 'Job Queue',   badge: 14 },
  { id: 'tracker',  icon: '◎', label: 'Tracker' },
  { id: 'settings', icon: '⚙', label: 'Settings' },
]

const PLATFORMS = [
  { id: 'linkedin', label: 'LinkedIn', color: '#0077B5', count: '892' },
  { id: 'naukri',   label: 'Naukri',   color: '#4CAF50', count: '1.4K' },
  { id: 'indeed',   label: 'Indeed',   color: '#F5A623', count: '671' },
]

export default function Sidebar({ active, onNav, stats }) {
  const [botStatus, setBotStatus] = useState({ running: false, applied: 0, message: 'Idle' })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const poll = async () => {
      try { setBotStatus(await getBotStatus()) } catch {}
    }
    poll()
    const id = setInterval(poll, 3000)
    return () => clearInterval(id)
  }, [])

  const handleToggleBot = async () => {
    setLoading(true)
    try {
      if (botStatus.running) {
        await stopBot()
      } else {
        await startBot()
        onNav('queue')
      }
      setBotStatus(await getBotStatus())
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }

  return (
    <aside className="flex flex-col bg-bg2 border-r border-border h-full overflow-hidden">
      {/* Brand */}
      <div className="px-4 py-5 border-b border-border">
        <div className="text-lg font-black tracking-tight"
          style={{ background: 'linear-gradient(135deg,#6B8AFF,#22D3A5)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
          ApplyBot
        </div>
        <div className="text-xs font-mono text-txt3 mt-0.5 uppercase tracking-widest">Auto-Apply Engine · Tech</div>
      </div>

      {/* Platform pills */}
      <div className="px-4 py-3 border-b border-border">
        <div className="text-xs font-mono text-txt3 uppercase tracking-widest mb-2">Active Platforms</div>
        {PLATFORMS.map(p => (
          <div key={p.id} className="flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-surface border border-border mb-1.5 last:mb-0">
            <div className="flex items-center gap-2">
              <div className="w-1.5 h-1.5 rounded-full flex-shrink-0" style={{ background: p.color }} />
              <span className="text-xs font-medium">{p.label}</span>
            </div>
            <span className="text-xs font-mono text-txt3">{p.count}</span>
          </div>
        ))}
      </div>

      {/* Nav */}
      <nav className="flex-1 px-2.5 py-2 flex flex-col gap-0.5 overflow-y-auto">
        {NAV.map(n => (
          <button
            key={n.id}
            className={`nav-btn${active === n.id ? ' active' : ''}`}
            onClick={() => onNav(n.id)}
          >
            <span className="w-4 text-center text-sm flex-shrink-0">{n.icon}</span>
            <span>{n.label}</span>
            {n.badge && (
              <span className="ml-auto bg-accent text-white text-xs px-1.5 py-0.5 rounded-full font-mono">
                {n.badge}
              </span>
            )}
          </button>
        ))}
      </nav>

      {/* Stats + Bot control */}
      <div className="px-4 py-3 border-t border-border">
        <div className="flex justify-between text-xs text-txt3 mb-1">
          <span>Applied today</span>
          <span className="font-mono font-semibold text-txt2">{stats?.today ?? 9}</span>
        </div>
        <div className="flex justify-between text-xs text-txt3 mb-1">
          <span>This week</span>
          <span className="font-mono font-semibold text-txt2">{stats?.week ?? 41}</span>
        </div>
        <div className="flex justify-between text-xs text-txt3 mb-3">
          <span>Avg match</span>
          <span className="font-mono font-semibold text-txt2">{stats?.avg_match ?? 86}%</span>
        </div>

        {botStatus.running && (
          <div className="text-xs font-mono text-green text-center mb-2 truncate">
            ▶ {botStatus.platform ?? 'Running'}… ({botStatus.applied} applied)
          </div>
        )}

        <button
          onClick={handleToggleBot}
          disabled={loading}
          className={`w-full py-2.5 rounded-xl text-sm font-bold tracking-wide transition-all ${
            botStatus.running
              ? 'bg-danger/20 border border-danger/40 text-danger hover:bg-danger/30'
              : 'text-white hover:-translate-y-0.5 hover:shadow-lg'
          }`}
          style={!botStatus.running ? {
            background: 'linear-gradient(135deg,#4F6EF7,#6B8AFF)',
            boxShadow: botStatus.running ? '' : '0 4px 14px rgba(79,110,247,.35)'
          } : {}}
        >
          {loading ? '⏳ Please wait...' : botStatus.running ? '⏹ Stop Bot' : '▶ Start Auto-Apply'}
        </button>
      </div>
    </aside>
  )
}
