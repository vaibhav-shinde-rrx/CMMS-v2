/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#0A2240',
          light: '#1B3A5C',
          dark: '#061728',
        },
        accent: {
          DEFAULT: '#4CAF50',
          light: '#66BB6A',
          dark: '#388E3C',
        },
        surface: '#F8F9FA',
        border: '#E2E8F0',
        muted: '#64748B',
        foreground: '#1E293B',
      },
    },
  },
  plugins: [],
}
