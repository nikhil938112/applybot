import { useState, useEffect } from 'react'
import Sidebar from './components/Sidebar'
import ProfilePage from './pages/ProfilePage'
import ResumePage from './pages/ResumePage'
import FiltersPage from './pages/FiltersPage'
import QueuePage from './pages/QueuePage'
import TrackerPage from './pages/TrackerPage'
import SettingsPage from './pages/SettingsPage'
import { getProfile, getStats } from './utils/api'

const DEFAULT_PROFILE = {
  personal: {
    full_name: 'Arjun Reddy', email: 'arjun.reddy@gmail.com',
    phone: '+91 98760 12345', location: 'Hyderabad, Telangana',
    linkedin_url: 'linkedin.com/in/arjun-reddy-dev', github_url: 'github.com/arjunreddy-dev'
  },
  experience: {
    current_title: 'Software Engineer', years: 3,
    current_company: 'Tech Mahindra', notice_period_days: 30,
    expected_ctc_lpa: '18-28', current_ctc_lpa: '14'
  },
  education: { degree: 'B.Tech Computer Science', institution: 'JNTU Hyderabad', year: 2021 },
  skills: ['Python','JavaScript','React','Node.js','Django','PostgreSQL','Redis','AWS','Docker','Kubernetes','Git','REST APIs','FastAPI','MongoDB'],
  cover_letter_template: "I'm excited to apply for the {role} position at {company}. With {years} years of hands-on experience in {skills}, I've built scalable systems that serve millions of users. I'd love to bring this expertise to your team.",
  filters: {
    job_titles: ['Software Engineer','SDE','SDE-2','Backend Engineer','Full Stack Developer','Python Developer'],
    locations: ['Hyderabad','Bangalore','Remote','Mumbai'],
    work_modes: ['Remote','Hybrid','On-site'],
    min_match_score: 78,
    max_applications_per_day: 25,
    skip_reapply_days: 90,
    experience_range: '2-5'
  },
  platforms: { linkedin: true, naukri: true, indeed: true }
}

const PAGE_TITLES = {
  profile: 'MY PROFILE', resume: 'RESUME / CV',
  filters: 'JOB FILTERS', queue: 'JOB QUEUE', tracker: 'TRACKER', settings: 'SETTINGS'
}

export default function App() {
  const [page, setPage] = useState('profile')
  const [profile, setProfile] = useState(DEFAULT_PROFILE)
  const [stats, setStats] = useState(null)
  const [backendOnline, setBackendOnline] = useState(false)

  useEffect(() => {
    // Try to load from backend; fall back to defaults silently
    getProfile()
      .then(p => { setProfile(p); setBackendOnline(true) })
      .catch(() => {})
    getStats().then(setStats).catch(() => {})
  }, [])

  return (
    <div className="flex h-screen overflow-hidden bg-bg">
      <div className="w-56 flex-shrink-0 h-full">
        <Sidebar active={page} onNav={setPage} stats={stats} />
      </div>

      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Topbar */}
        <div className="flex items-center justify-between px-6 h-14 border-b border-border flex-shrink-0 bg-bg">
          <div className="flex items-center gap-3">
            <h1 className="text-sm font-bold tracking-tight">{PAGE_TITLES[page]}</h1>
            {!backendOnline && (
              <span className="text-xs font-mono px-2 py-0.5 rounded-full bg-amber/10 text-amber border border-amber/25">
                ⚠ Backend offline — run python main.py --api
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <div className={`w-1.5 h-1.5 rounded-full ${backendOnline ? 'bg-green pulse-dot' : 'bg-txt3'}`} />
            <span className="text-xs font-mono text-txt3">{backendOnline ? 'Connected' : 'Local mode'}</span>
          </div>
        </div>

        {/* Page content */}
        <div className="flex-1 overflow-y-auto px-6 py-5">
          {page === 'profile'  && <ProfilePage  profile={profile} setProfile={setProfile} />}
          {page === 'resume'   && <ResumePage   profile={profile} setProfile={setProfile} />}
          {page === 'filters'  && <FiltersPage  profile={profile} setProfile={setProfile} />}
          {page === 'queue'    && <QueuePage    profile={profile} />}
          {page === 'tracker'  && <TrackerPage  />}
          {page === 'settings' && <SettingsPage profile={profile} setProfile={setProfile} />}
        </div>
      </main>
    </div>
  )
}
