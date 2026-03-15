import { useState } from 'react'
import Toggle from '../components/Toggle'
import { saveProfile } from '../utils/api'

export default function SettingsPage({ profile, setProfile }) {
  const [saved, setSaved] = useState(false)
  const [headless, setHeadless] = useState(false)
  const [minDelay, setMinDelay] = useState(2)
  const [maxDelay, setMaxDelay] = useState(5)
  const [notifications, setNotifications] = useState(true)
  const [exportMsg, setExportMsg] = useState('')

  const handleSave = async () => {
    try {
      await saveProfile(profile)
      setSaved(true)
      setTimeout(() => setSaved(false), 1800)
    } catch (e) { console.error(e) }
  }

  const handleExport = async (type) => {
    setExportMsg(`Exporting as ${type.toUpperCase()}...`)
    try {
      const res = await fetch(`/api/export/${type}`)
      if (res.ok) {
        const blob = await res.blob()
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `applications.${type}`
        a.click()
        setExportMsg(`✅ Exported as ${type.toUpperCase()}`)
      } else {
        setExportMsg('⚠ Export failed — start backend with: python main.py --api')
      }
    } catch {
      setExportMsg('⚠ Backend not running. Run: cd backend && python main.py --api')
    }
    setTimeout(() => setExportMsg(''), 4000)
  }

  return (
    <div className="fade-in max-w-xl">
      <div className="flex gap-2 mb-4">
        <button className={`btn btn-sm ${saved ? 'border-green/40 text-green bg-green/10' : ''}`} onClick={handleSave}>
          {saved ? '✓ Saved' : '💾 Save Settings'}
        </button>
      </div>

      {/* Bot behaviour */}
      <div className="card">
        <div className="card-title">Bot Behaviour</div>

        <div className="flex items-center justify-between py-3 border-b border-border">
          <div>
            <div className="text-sm font-medium">Run browser in background</div>
            <div className="text-xs text-txt3 font-mono mt-0.5">Headless mode — no visible browser window</div>
          </div>
          <Toggle checked={headless} onChange={setHeadless} />
        </div>

        <div className="flex items-center justify-between py-3 border-b border-border">
          <div>
            <div className="text-sm font-medium">Desktop notifications</div>
            <div className="text-xs text-txt3 font-mono mt-0.5">Alert when bot completes a session</div>
          </div>
          <Toggle checked={notifications} onChange={setNotifications} />
        </div>

        <div className="pt-3">
          <label className="text-xs font-mono text-txt3 uppercase tracking-wide">Min delay between actions (sec)</label>
          <div className="flex items-center gap-3 mt-2">
            <input type="range" min="1" max="10" value={minDelay} className="flex-1 accent-accent"
              onChange={e => setMinDelay(Number(e.target.value))} />
            <span className="text-accent2 font-mono font-bold text-sm min-w-[32px]">{minDelay}s</span>
          </div>
        </div>

        <div className="pt-3">
          <label className="text-xs font-mono text-txt3 uppercase tracking-wide">Max delay between actions (sec)</label>
          <div className="flex items-center gap-3 mt-2">
            <input type="range" min="2" max="15" value={maxDelay} className="flex-1 accent-accent"
              onChange={e => setMaxDelay(Number(e.target.value))} />
            <span className="text-accent2 font-mono font-bold text-sm min-w-[32px]">{maxDelay}s</span>
          </div>
        </div>
      </div>

      {/* Export */}
      <div className="card">
        <div className="card-title">Export Application Data</div>
        <p className="text-xs text-txt3 font-mono mb-3">Download your full application history</p>
        <div className="flex gap-2">
          <button className="btn btn-sm" onClick={() => handleExport('csv')}>📄 Export CSV</button>
          <button className="btn btn-sm" onClick={() => handleExport('xlsx')}>📊 Export Excel</button>
        </div>
        {exportMsg && (
          <p className="text-xs font-mono text-txt2 mt-2">{exportMsg}</p>
        )}
      </div>

      {/* Danger zone */}
      <div className="card border-danger/20">
        <div className="card-title text-danger/70">Danger Zone</div>
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm font-medium">Clear application history</div>
            <div className="text-xs text-txt3 font-mono mt-0.5">Deletes all tracked applications permanently</div>
          </div>
          <button className="btn btn-sm btn-danger"
            onClick={() => confirm('Delete all application history? This cannot be undone.') && fetch('/api/applications/clear', { method: 'DELETE' })}>
            🗑 Clear
          </button>
        </div>
      </div>

      {/* About */}
      <div className="card">
        <div className="card-title">About</div>
        <div className="font-mono text-xs text-txt3 space-y-1.5">
          <div>Version: <span className="text-txt2">1.0.0</span></div>
          <div>Backend: <span className="text-txt2">FastAPI + Playwright</span></div>
          <div>AI: <span className="text-txt2">Claude claude-sonnet-4-6</span></div>
          <div>Platforms: <span className="text-txt2">LinkedIn · Naukri · Indeed</span></div>
          <div className="pt-2 border-t border-border">
            Docs: <a href="#" className="text-accent2 hover:underline">docs/SETUP.md</a>
          </div>
        </div>
      </div>
    </div>
  )
}
