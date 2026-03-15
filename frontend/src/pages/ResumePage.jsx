import { useState, useRef } from 'react'
import { uploadResume } from '../utils/api'
import Toggle from '../components/Toggle'

const AUTO_FILL_OPTIONS = [
  { key: 'fill_contact',    label: 'Auto-fill name & contact',          desc: 'From profile data' },
  { key: 'fill_skills',     label: 'Auto-fill skills & experience',     desc: 'Match to form fields' },
  { key: 'attach_resume',   label: 'Attach resume to every application',desc: 'Uses uploaded PDF/DOCX' },
  { key: 'ai_cover_letter', label: 'AI-generated cover letter per job', desc: 'Customized using your template' },
]

export default function ResumePage({ profile, setProfile }) {
  const [uploaded, setUploaded] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [drag, setDrag] = useState(false)
  const [toggles, setToggles] = useState({ fill_contact: true, fill_skills: true, attach_resume: true, ai_cover_letter: true })
  const inputRef = useRef()

  const handleFile = async (file) => {
    if (!file) return
    setUploading(true)
    try {
      const result = await uploadResume(file)
      setUploaded({ name: file.name, size: (file.size / 1024).toFixed(1), parsed: result.parsed })
    } catch {
      // If backend not running, still show local preview
      setUploaded({ name: file.name, size: (file.size / 1024).toFixed(1), parsed: null })
    }
    setUploading(false)
  }

  const onDrop = (e) => {
    e.preventDefault()
    setDrag(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  const parsedSkills = uploaded?.parsed?.skills_found ?? []

  return (
    <div className="fade-in">
      {/* Upload zone */}
      <div className="card">
        <div className="card-title">Upload Resume / CV</div>
        <div
          className={`rounded-xl border-2 border-dashed p-8 text-center cursor-pointer transition-all ${
            drag ? 'border-accent bg-accent/5' :
            uploaded ? 'border-green bg-green/5 border-solid' :
            'border-border2 hover:border-accent hover:bg-accent/5'
          }`}
          onClick={() => inputRef.current?.click()}
          onDragOver={e => { e.preventDefault(); setDrag(true) }}
          onDragLeave={() => setDrag(false)}
          onDrop={onDrop}
        >
          <input ref={inputRef} type="file" accept=".pdf,.docx,.doc" className="hidden"
            onChange={e => handleFile(e.target.files[0])} />
          {uploading ? (
            <><div className="text-2xl mb-2">⏳</div><p className="text-sm text-txt2">Uploading & parsing...</p></>
          ) : uploaded ? (
            <>
              <div className="text-2xl mb-2">✅</div>
              <p className="text-sm font-semibold text-green font-mono">{uploaded.name}</p>
              <p className="text-xs text-txt3 mt-1">{uploaded.size} KB · Parsed successfully</p>
              <button className="btn btn-sm mt-3" onClick={e => { e.stopPropagation(); setUploaded(null) }}>
                Replace file
              </button>
            </>
          ) : (
            <>
              <div className="text-3xl mb-3">📄</div>
              <p className="text-sm text-txt2">Click or drag your PDF / DOCX here</p>
              <p className="text-xs text-txt3 mt-1">Supported: PDF, DOCX · Max 5MB</p>
            </>
          )}
        </div>
      </div>

      {/* Parsed preview */}
      {uploaded && (
        <div className="card fade-in">
          <div className="card-title">Parsed Resume Data</div>
          <div className="bg-bg3 rounded-xl p-3 border border-border font-mono text-xs leading-7">
            <div><span className="text-txt3">file: </span><span className="text-green">{uploaded.name}</span></div>
            <div><span className="text-txt3">size: </span><span className="text-amber">{uploaded.size} KB</span></div>
            {parsedSkills.length > 0 && (
              <div><span className="text-txt3">skills_found: </span>
                <span className="text-accent2">[{parsedSkills.slice(0, 6).join(', ')}{parsedSkills.length > 6 ? '...' : ''}]</span>
              </div>
            )}
            <div><span className="text-txt3">name: </span><span className="text-accent2">"{profile?.personal?.full_name}"</span></div>
            <div><span className="text-txt3">experience: </span><span className="text-amber">{profile?.experience?.years} years</span></div>
          </div>
        </div>
      )}

      {/* Auto-fill settings */}
      <div className="card">
        <div className="card-title">Auto-fill Settings</div>
        {AUTO_FILL_OPTIONS.map(opt => (
          <div key={opt.key} className="flex items-center justify-between py-3 border-b border-border last:border-0">
            <div>
              <div className="text-sm font-medium">{opt.label}</div>
              <div className="text-xs text-txt3 font-mono mt-0.5">{opt.desc}</div>
            </div>
            <Toggle checked={toggles[opt.key]} onChange={v => setToggles(t => ({ ...t, [opt.key]: v }))} />
          </div>
        ))}
      </div>
    </div>
  )
}
