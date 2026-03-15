import { useState } from 'react'
import Toggle from '../components/Toggle'
import { saveProfile } from '../utils/api'

const AUTOMATIONS = [
  { key: 'skip_duplicates',   label: 'Skip duplicate applications',           desc: 'Cross-check across all platforms' },
  { key: 'skip_reapply',      label: 'Skip companies applied to in 90 days',  desc: 'Prevents reapplication cooldown' },
  { key: 'skip_no_salary',    label: 'Skip if salary not disclosed',          desc: 'Require CTC info in listing' },
  { key: 'prefer_easy_apply', label: 'Prefer Easy Apply / Quick Apply',       desc: 'LinkedIn Easy Apply, Naukri Quick Apply' },
  { key: 'pause_weekends',    label: 'Pause on weekends',                     desc: 'Apply Mon–Fri only' },
]

export default function FiltersPage({ profile, setProfile }) {
  const filters = profile?.filters ?? {}
  const platforms = profile?.platforms ?? {}
  const [saved, setSaved] = useState(false)
  const [autoToggles, setAutoToggles] = useState({
    skip_duplicates: true, skip_reapply: true, skip_no_salary: false,
    prefer_easy_apply: true, pause_weekends: false
  })

  const setFilter = (key, val) =>
    setProfile(prev => ({ ...prev, filters: { ...prev.filters, [key]: val } }))

  const setPlatform = (key, val) =>
    setProfile(prev => ({ ...prev, platforms: { ...prev.platforms, [key]: val } }))

  const handleSave = async () => {
    try { await saveProfile(profile); setSaved(true); setTimeout(() => setSaved(false), 1800) }
    catch (e) { console.error(e) }
  }

  return (
    <div className="fade-in">
      <div className="flex gap-2 mb-4">
        <button className={`btn btn-sm ${saved ? 'border-green/40 text-green bg-green/10' : ''}`} onClick={handleSave}>
          {saved ? '✓ Saved' : '💾 Save Filters'}
        </button>
      </div>

      {/* Platforms */}
      <div className="card">
        <div className="card-title">Platforms</div>
        {[
          { id: 'linkedin', label: 'LinkedIn', desc: '892 matching jobs found',  color: '#0077B5' },
          { id: 'naukri',   label: 'Naukri',   desc: '1,413 matching jobs found', color: '#4CAF50' },
          { id: 'indeed',   label: 'Indeed',   desc: '671 matching jobs found',  color: '#F5A623' },
        ].map(p => (
          <div key={p.id} className="flex items-center justify-between py-3 border-b border-border last:border-0">
            <div className="flex items-center gap-2.5">
              <div className="w-2 h-2 rounded-full flex-shrink-0" style={{ background: p.color }} />
              <div>
                <div className="text-sm font-medium">{p.label}</div>
                <div className="text-xs text-txt3 font-mono mt-0.5">{p.desc}</div>
              </div>
            </div>
            <Toggle checked={platforms[p.id] ?? true} onChange={v => setPlatform(p.id, v)} />
          </div>
        ))}
      </div>

      {/* Job Criteria */}
      <div className="card">
        <div className="card-title">Job Requirements</div>
        <div className="grid grid-cols-2 gap-2.5 mb-4">
          <div className="field col-span-2">
            <label>Job Title Keywords</label>
            <input
              value={(filters.job_titles ?? []).join(', ')}
              onChange={e => setFilter('job_titles', e.target.value.split(',').map(s => s.trim()).filter(Boolean))}
            />
          </div>
          <div className="field col-span-2">
            <label>Locations</label>
            <input
              value={(filters.locations ?? []).join(', ')}
              onChange={e => setFilter('locations', e.target.value.split(',').map(s => s.trim()).filter(Boolean))}
            />
          </div>
          <div className="field">
            <label>Work Mode</label>
            <select value={filters.work_modes?.[0] ?? 'Any'} onChange={e => setFilter('work_modes', [e.target.value])}>
              <option>Any</option><option>Remote</option><option>Hybrid</option><option>On-site</option>
            </select>
          </div>
          <div className="field">
            <label>Experience Range</label>
            <select value={filters.experience_range ?? '2-5'} onChange={e => setFilter('experience_range', e.target.value)}>
              <option>0-2</option><option>1-3</option><option>2-5</option><option>3-6</option><option>Any</option>
            </select>
          </div>
          <div className="field">
            <label>Expected CTC (LPA)</label>
            <input value={profile?.experience?.expected_ctc_lpa ?? ''} readOnly className="opacity-60 cursor-not-allowed" />
          </div>
          <div className="field">
            <label>Company Size</label>
            <select>
              <option>Any</option><option>Startup (&lt;50)</option><option>Mid (50–500)</option><option>Large (500+)</option>
            </select>
          </div>
        </div>

        {/* Sliders */}
        <div className="space-y-4">
          <div>
            <label className="text-xs font-mono text-txt3 uppercase tracking-wide">
              Min Match Score to Auto-Apply
            </label>
            <div className="flex items-center gap-3 mt-2">
              <input type="range" min="50" max="100" value={filters.min_match_score ?? 78} className="flex-1 accent-accent"
                onChange={e => setFilter('min_match_score', Number(e.target.value))} />
              <span className="text-accent2 font-mono font-bold text-sm min-w-[44px]">
                {filters.min_match_score ?? 78}%
              </span>
            </div>
          </div>
          <div>
            <label className="text-xs font-mono text-txt3 uppercase tracking-wide">
              Max Applications Per Day
            </label>
            <div className="flex items-center gap-3 mt-2">
              <input type="range" min="5" max="60" value={filters.max_applications_per_day ?? 25} className="flex-1 accent-accent"
                onChange={e => setFilter('max_applications_per_day', Number(e.target.value))} />
              <span className="text-accent2 font-mono font-bold text-sm min-w-[44px]">
                {filters.max_applications_per_day ?? 25}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Automation rules */}
      <div className="card">
        <div className="card-title">Automation Rules</div>
        {AUTOMATIONS.map(opt => (
          <div key={opt.key} className="flex items-center justify-between py-3 border-b border-border last:border-0">
            <div>
              <div className="text-sm font-medium">{opt.label}</div>
              <div className="text-xs text-txt3 font-mono mt-0.5">{opt.desc}</div>
            </div>
            <Toggle checked={autoToggles[opt.key]} onChange={v => setAutoToggles(t => ({ ...t, [opt.key]: v }))} />
          </div>
        ))}
      </div>
    </div>
  )
}
