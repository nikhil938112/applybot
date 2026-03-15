import { useState, useEffect } from 'react'
import AIBar from '../components/AIBar'
import { getApplications, getBotStatus } from '../utils/api'

const PLATFORM_COLOR = { linkedin: '#0077B5', naukri: '#4CAF50', indeed: '#F5A623' }

const MOCK_JOBS = [
  { id:1,  title:'SDE-2 (Python / Django)',   company:'Razorpay', av:'RZ', match:93, platform:'linkedin', location:'Hyderabad', mode:'Hybrid',  status:'applied' },
  { id:2,  title:'Backend Engineer · Node.js', company:'Swiggy',   av:'SW', match:89, platform:'naukri',   location:'Bangalore', mode:'Hybrid',  status:'applied' },
  { id:3,  title:'Full Stack Developer',       company:'Zepto',    av:'ZP', match:85, platform:'linkedin', location:'Mumbai',    mode:'Hybrid',  status:'applying'},
  { id:4,  title:'SDE-2 · Microservices',      company:'PhonePe',  av:'PP', match:94, platform:'naukri',   location:'Bangalore', mode:'On-site', status:'applied' },
  { id:5,  title:'Python Developer',           company:'Paytm',    av:'PT', match:80, platform:'indeed',   location:'Noida',     mode:'Hybrid',  status:'pending' },
  { id:6,  title:'React + Node Engineer',      company:'Meesho',   av:'MS', match:83, platform:'linkedin', location:'Remote',    mode:'Remote',  status:'pending' },
  { id:7,  title:'Backend Architect',          company:'Dream11',  av:'D1', match:91, platform:'linkedin', location:'Mumbai',    mode:'Hybrid',  status:'pending' },
  { id:8,  title:'Data Engineer · AWS',        company:'Flipkart', av:'FK', match:88, platform:'naukri',   location:'Bangalore', mode:'Hybrid',  status:'pending' },
  { id:9,  title:'DevOps / Cloud Engineer',    company:'Freshworks',av:'FW',match:76, platform:'indeed',   location:'Chennai',   mode:'On-site', status:'pending' },
  { id:10, title:'Software Engineer · APIs',   company:'CRED',     av:'CR', match:90, platform:'linkedin', location:'Bangalore', mode:'Remote',  status:'pending' },
  { id:11, title:'ML Engineer (Applied)',      company:'Ola',      av:'OL', match:79, platform:'naukri',   location:'Remote',    mode:'Remote',  status:'pending' },
  { id:12, title:'SDE-1 · Full Stack',         company:'Dunzo',    av:'DZ', match:72, platform:'indeed',   location:'Bangalore', mode:'Hybrid',  status:'pending' },
  { id:13, title:'Senior Software Engineer',   company:'Groww',    av:'GW', match:87, platform:'linkedin', location:'Remote',    mode:'Remote',  status:'pending' },
  { id:14, title:'Data Analyst',               company:'WiPro',    av:'WP', match:54, platform:'naukri',   location:'Hyderabad', mode:'On-site', status:'skipped' },
]

const FILTERS = ['all', 'pending', 'applying', 'applied', 'skipped']

export default function QueuePage({ profile }) {
  const [jobs, setJobs] = useState(MOCK_JOBS)
  const [filter, setFilter] = useState('all')
  const [selected, setSelected] = useState(null)
  const [aiState, setAiState] = useState({ show: false, message: '', progress: 0 })
  const minMatch = profile?.filters?.min_match_score ?? 78

  // Poll bot status
  useEffect(() => {
    const id = setInterval(async () => {
      try {
        const s = await getBotStatus()
        if (s.running) {
          setAiState({ show: true, message: s.message, progress: (s.applied / 25) * 100 })
        } else if (aiState.show && !s.running) {
          setAiState(a => ({ ...a, message: s.message }))
        }
      } catch {}
    }, 3000)
    return () => clearInterval(id)
  }, [aiState.show])

  const visible = jobs.filter(j => filter === 'all' || j.status === filter)

  return (
    <div className="fade-in">
      <AIBar show={aiState.show} message={aiState.message} progress={aiState.progress} label="Applying Now" />

      {/* Filter chips */}
      <div className="flex gap-2 items-center mb-3 flex-wrap">
        {FILTERS.map(f => (
          <button key={f}
            className={`px-3 py-1.5 rounded-full border text-xs font-medium transition-all capitalize ${
              filter === f
                ? 'bg-accent/10 text-accent2 border-accent/30'
                : 'bg-surface border-border text-txt2 hover:text-txt hover:border-border2'
            }`}
            onClick={() => setFilter(f)}
          >{f}</button>
        ))}
        <span className="ml-auto text-xs text-txt3 font-mono">{visible.length} jobs</span>
      </div>

      {/* Job list */}
      <div className="space-y-2">
        {visible.map(job => (
          <div key={job.id}
            className={`flex items-start gap-3 p-3.5 rounded-2xl border cursor-pointer transition-all ${
              selected === job.id
                ? 'border-accent bg-accent/5'
                : 'border-border bg-surface hover:border-border2 hover:bg-surface2'
            }`}
            onClick={() => setSelected(job.id === selected ? null : job.id)}
          >
            {/* Avatar */}
            <div className="w-10 h-10 rounded-xl bg-bg3 border border-border flex items-center justify-center text-xs font-black text-txt2 font-mono flex-shrink-0">
              {job.av}
            </div>

            {/* Info */}
            <div className="flex-1 min-w-0">
              <div className="text-sm font-bold truncate">{job.title}</div>
              <div className="text-xs text-txt2 mt-0.5">{job.company}</div>
              <div className="flex gap-1.5 flex-wrap mt-2">
                <span className="pill text-xs font-mono"
                  style={{ background: `${PLATFORM_COLOR[job.platform]}15`, color: PLATFORM_COLOR[job.platform], borderColor: `${PLATFORM_COLOR[job.platform]}35` }}>
                  {job.platform}
                </span>
                <span className="pill bg-surface2 text-txt3 border-border text-xs">{job.location}</span>
                <span className="pill bg-amber/10 text-amber border-amber/25 text-xs">{job.mode}</span>
                <span className="pill bg-green/10 text-green border-green/25 text-xs">✓ {job.match}% match</span>
              </div>
            </div>

            {/* Status + score */}
            <div className="flex flex-col items-end gap-2 flex-shrink-0">
              <span className={`pill status-${job.status} text-xs`}>
                {job.status.charAt(0).toUpperCase() + job.status.slice(1)}
              </span>
              <span className={`text-lg font-black font-mono ${job.match >= minMatch ? 'text-accent2' : 'text-txt3'}`}>
                {job.match}<span className="text-xs text-txt3">%</span>
              </span>
            </div>
          </div>
        ))}
      </div>

      {visible.length === 0 && (
        <div className="text-center py-12 text-txt3 font-mono text-sm">No jobs in this category</div>
      )}
    </div>
  )
}
