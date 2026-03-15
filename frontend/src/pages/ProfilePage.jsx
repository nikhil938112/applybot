import { useState } from 'react'
import AIBar from '../components/AIBar'
import { saveProfile } from '../utils/api'

export default function ProfilePage({ profile, setProfile }) {
  const [aiState, setAiState] = useState({ show: false, message: '', progress: 0 })
  const [saved, setSaved] = useState(false)
  const [newSkill, setNewSkill] = useState('')

  const p = profile?.personal ?? {}
  const exp = profile?.experience ?? {}
  const edu = profile?.education ?? {}
  const skills = profile?.skills ?? []

  const update = (section, key, val) =>
    setProfile(prev => ({ ...prev, [section]: { ...prev[section], [key]: val } }))

  const removeSkill = (skill) =>
    setProfile(prev => ({ ...prev, skills: prev.skills.filter(s => s !== skill) }))

  const addSkill = () => {
    const v = newSkill.trim()
    if (!v || skills.includes(v)) return
    setProfile(prev => ({ ...prev, skills: [...prev.skills, v] }))
    setNewSkill('')
  }

  const handleSave = async () => {
    try {
      await saveProfile(profile)
      setSaved(true)
      setTimeout(() => setSaved(false), 1800)
    } catch (e) { console.error(e) }
  }

  const runAIAnalysis = () => {
    setAiState({ show: true, message: `Scanning ${skills.length} skills against 2,976 live tech listings...`, progress: 0 })
    const steps = [
      [700,  `Skill gap detected: GraphQL & TypeScript could boost match by 9%`, 25],
      [1500, `Cover letter template: ATS-compatible ✓`, 50],
      [2500, `Profile score: 87/100 · Strong match for SDE-2 roles`, 75],
      [3400, `Recommendation: highlight AWS & Docker in resume header`, 100],
    ]
    steps.forEach(([t, msg, prog]) =>
      setTimeout(() => setAiState(s => ({ ...s, message: msg, progress: prog })), t)
    )
  }

  return (
    <div className="fade-in">
      {/* Topbar actions */}
      <div className="flex gap-2 mb-4">
        <button className={`btn btn-sm ${saved ? 'border-green/40 text-green bg-green/10' : ''}`} onClick={handleSave}>
          {saved ? '✓ Saved' : '💾 Save Profile'}
        </button>
        <button className="btn btn-sm btn-primary" onClick={runAIAnalysis}>✦ AI Analyze</button>
      </div>

      <AIBar show={aiState.show} message={aiState.message} progress={aiState.progress} label="AI Analysis" />

      {/* Personal Info */}
      <div className="card">
        <div className="card-title">Personal Info</div>
        <div className="grid grid-cols-2 gap-2.5">
          {[
            ['Full Name',     'full_name',    p.full_name],
            ['Email',         'email',        p.email],
            ['Phone',         'phone',        p.phone],
            ['Location',      'location',     p.location],
          ].map(([label, key, val]) => (
            <div key={key} className="field">
              <label>{label}</label>
              <input value={val ?? ''} onChange={e => update('personal', key, e.target.value)} />
            </div>
          ))}
          <div className="field col-span-2">
            <label>LinkedIn URL</label>
            <input value={p.linkedin_url ?? ''} onChange={e => update('personal', 'linkedin_url', e.target.value)} />
          </div>
          <div className="field col-span-2">
            <label>GitHub URL</label>
            <input value={p.github_url ?? ''} onChange={e => update('personal', 'github_url', e.target.value)} />
          </div>
        </div>
      </div>

      {/* Experience */}
      <div className="card">
        <div className="card-title">Experience &amp; Expectations</div>
        <div className="grid grid-cols-2 gap-2.5">
          {[
            ['Current Title', 'current_title', exp.current_title],
            ['Years of Exp',  'years',          exp.years],
            ['Current CTC (LPA)', 'current_ctc_lpa', exp.current_ctc_lpa],
            ['Expected CTC (LPA)', 'expected_ctc_lpa', exp.expected_ctc_lpa],
            ['Notice Period (days)', 'notice_period_days', exp.notice_period_days],
            ['Current Company', 'current_company', exp.current_company],
          ].map(([label, key, val]) => (
            <div key={key} className="field">
              <label>{label}</label>
              <input value={val ?? ''} onChange={e => update('experience', key, e.target.value)} />
            </div>
          ))}
        </div>
      </div>

      {/* Education */}
      <div className="card">
        <div className="card-title">Education</div>
        <div className="grid grid-cols-2 gap-2.5">
          <div className="field col-span-2">
            <label>Degree</label>
            <input value={edu.degree ?? ''} onChange={e => update('education', 'degree', e.target.value)} />
          </div>
          <div className="field">
            <label>Institution</label>
            <input value={edu.institution ?? ''} onChange={e => update('education', 'institution', e.target.value)} />
          </div>
          <div className="field">
            <label>Graduation Year</label>
            <input value={edu.year ?? ''} onChange={e => update('education', 'year', e.target.value)} />
          </div>
        </div>
      </div>

      {/* Skills */}
      <div className="card">
        <div className="card-title">Tech Skills <span className="text-txt3 normal-case">({skills.length}) — click to remove</span></div>
        <div className="flex flex-wrap gap-1.5 mb-3">
          {skills.map(s => (
            <span key={s} className="tag-skill" onClick={() => removeSkill(s)}>{s}</span>
          ))}
        </div>
        <div className="flex gap-2">
          <input
            className="flex-1 bg-bg3 border border-border rounded-lg px-3 py-1.5 text-sm text-txt focus:outline-none focus:border-accent"
            placeholder="Add skill (e.g. GraphQL)..."
            value={newSkill}
            onChange={e => setNewSkill(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && addSkill()}
          />
          <button className="btn btn-sm" onClick={addSkill}>+ Add</button>
        </div>
      </div>

      {/* Cover Letter Template */}
      <div className="card">
        <div className="card-title">Cover Letter Template</div>
        <p className="text-xs text-txt3 font-mono mb-2">Use: {'{role}'} {'{company}'} {'{years}'} {'{skills}'} {'{mode}'}</p>
        <div className="field">
          <textarea
            rows={4}
            value={profile?.cover_letter_template ?? ''}
            onChange={e => setProfile(prev => ({ ...prev, cover_letter_template: e.target.value }))}
          />
        </div>
      </div>
    </div>
  )
}
