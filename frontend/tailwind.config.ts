import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        forensic: {
          bg: '#0A0D14',
          surface: '#111827',
          border: '#1F2937',
          accent: '#F59E0B',
          alert: '#EF4444',
          safe: '#10B981',
          muted: '#6B7280',
        }
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'monospace'],
        display: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
export default config
