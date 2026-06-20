/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        background: '#000000',
        'background-secondary': '#0a0a0a',
        surface: '#111111',
        'surface-elevated': '#1a1a1a',
        border: '#1e1e1e',
        'border-hover': '#2e2e2e',
        'text-primary': '#e0e0e0',
        'text-secondary': '#888888',
        'text-muted': '#666666',
        accent: { DEFAULT: '#22c55e', dark: '#16a34a', light: '#4ade80' },
        'accent-teal': '#14b8a6',
        'accent-blue': '#3b82f6',
        success: '#22c55e',
        warning: '#eab308',
        error: '#ef4444',
      },
      fontFamily: {
        sans: ['Fira Code', 'Share Tech Mono', 'monospace'],
        mono: ['Fira Code', 'Share Tech Mono', 'monospace'],
        heading: ['Share Tech Mono', 'Fira Code', 'monospace'],
      },
      fontSize: { '2xs': '0.625rem' },
    },
  },
  plugins: [],
};
