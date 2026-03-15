export default function Toggle({ checked, onChange }) {
  return (
    <div
      className={`toggle-track${checked ? ' on' : ''}`}
      onClick={() => onChange(!checked)}
    >
      <div className="toggle-thumb" />
    </div>
  )
}
