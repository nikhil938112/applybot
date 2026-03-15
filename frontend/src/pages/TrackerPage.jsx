import { useState, useEffect } from 'react'
import { getStats } from '../utils/api'

const FALLBACK_STATS = {
  total_applied: 53, shortlisted: 11, interviews: 4, avg_match: 86,
  by_platform: { linkedin: 21, naukri: 24, indeed: 8 }
}

const TIMELINE = [
  { status: 'applied',  title: 'Applied → SDE-2 at Razorpay',        sub: 'Match: 93% · LinkedIn Easy Apply · Cover letter attached', time: '4m ago',  color: '#22D3A5' },
  { status: 'applied',  title: 'Applied → Backend Engineer at Swiggy', sub: 'Match: 89% · Naukri Quick Apply · Resume auto-filled',    time: '18m ago', color: '#22D3A5' },
  { status: 'skipped',  title: 'Skipped → Data Analyst at WiPro',     sub: 'Match: 54% · Below 78% threshold',                        time: '25m ago', color: '#F5A623' },
  { status: 'interview',title: 'Interview Invite → Full Stack at Zepto',sub: 'Email received · Scheduled Mon 10am',                   time: '1h ago',  color: '#6B8AFF' },
  { status: 'applied',  title: 'Applied → Node.js Engineer at CRED',   sub: 'Match: 91% · LinkedIn · AI cover letter generated',      time: '2h ago',  color: '#22D3A5' },
  { status: 'applied',  title: 'Applied → SDE-2 at PhonePe',           sub: 'Match: 94% · Naukri · Duplicate check passed',           time: '3h ago',  color: '#22D3A5' },
  { status: 'applied',  title: 'Applied → Senior SDE at Groww',        sub: 'Match: 87% · LinkedIn Easy Apply',                      time: '4h ago',  color: '#22D3A5' },
]

const PLATFORM_META = [
  { id: 'linkedin', label: 'LinkedIn', color: '#0077B5', max: 30 },
  { id: 'naukri',   label: 'Naukri',   color: '#4CAF50', max: 30 },
  { id: 'indeed',   label: 'Indeed',   color: '#F5A623', max: 30 },
]

export default function TrackerPage() {
  const [stats, setStats] = useState(FALLBACK_STATS)

  useEffect(() => {
    getStats().then(s => {
      if (s?.total_applied !== undefined) setStats({ ...FALLBACK_STATS, ...s })
    }).catch(() => {})
  }, [])

  const STAT_CARDS = [
    { label: 'Total Applied', value: stats.total_applied, color: '#6B8AFF' },
    { label: 'Shortlisted',   value: stats.shortlisted ?? 11, color: '#22D3A5' },
    { label: 'Interviews',    value: stats.interviews ?? 4,  color: '#F5A623' },
    { label: 'Avg Match',     value: `${stats.avg_match ?? 86}%`, color: '#E8ECF8' },
  ]

  return (
    <div className="fade-in">
      {/* Stat cards */}
      <div className="grid grid-cols-4 gap-2.5 mb-4">
        {STAT_CARDS.map(s => (
          <div key={s.label} className="bg-surface border border-border rounded-2xl p-3.5 text-center">
            <div className="text-2xl font-black font-mono" style={{ color: s.color }}>{s.value}</div>
            <div className="text-xs text-txt3 font-mono uppercase tracking-wide mt-1">{s.label}</div>
          </div>
        ))}
      </div>

      {/* Platform breakdown */}
      <div className="card-title">By Platform</div>
      <div className="grid grid-cols-3 gap-2.5 mb-4">
        {PLATFORM_META.map(p => {
          const count = stats.by_platform?.[p.id] ?? 0
          const pct = Math.round((count / p.max) * 100)
          return (
            <div key={p.id} className="bg-surface border border-border rounded-2xl p-3.5">
              <div className="text-xs font-mono text-txt3 uppercase tracking-wide mb-1">{p.label}</div>
              <div className="text-2xl font-black font-mono" style={{ color: p.color }}>{count}</div>
              <div className="h-1 bg-border rounded-full mt-2 overflow-hidden">
                <div className="h-full rounded-full transition-all duration-700" style={{ width: `${pct}%`, background: p.color }} />
              </div>
            </div>
          )
        })}
      </div>

      {/* Activity log */}
      <div className="card">
        <div className="card-title">Activity Log</div>
        {TIMELINE.map((item, i) => (
          <div key={i} className="flex gap-3 py-3 border-b border-border last:border-0">
            <div className="w-2 h-2 rounded-full mt-1.5 flex-shrink-0" style={{ background: item.color }} />
            <div className="flex-1 min-w-0">
              <div className="text-sm font-semibold">{item.title}</div>
              <div className="text-xs text-txt3 font-mono mt-1">{item.sub}</div>
            </div>
            <div className="text-xs text-txt3 font-mono whitespace-nowrap">{item.time}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
