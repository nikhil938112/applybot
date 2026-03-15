/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Syne', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      colors: {
        bg: '#0A0C10',
        bg2: '#111420',
        bg3: '#181C28',
        surface: '#1E2335',
        surface2: '#252B40',
        border: '#2A3050',
        border2: '#3A4570',
        accent: '#4F6EF7',
        accent2: '#6B8AFF',
        green: '#22D3A5',
        amber: '#F5A623',
        danger: '#F75A5A',
        txt: '#E8ECF8',
        txt2: '#8B95B8',
        txt3: '#505878',
      }
    }
  },
  plugins: []
}
