/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // ERP Brand Colors (from Phase 1)
        primary: {
          50: '#e6eef7',
          100: '#cdddef',
          200: '#9bbcde',
          300: '#699ace',
          400: '#3779bd',
          500: '#0A2540', // Deep Navy Blue
          600: '#081e33',
          700: '#061626',
          800: '#040f1a',
          900: '#02070d',
        },
        secondary: {
          50: '#e7f8ef',
          100: '#cff1df',
          200: '#9fe3bf',
          300: '#6fd59f',
          400: '#3fc77f',
          500: '#2FBF71', // Fresh Green
          600: '#25995a',
          700: '#1c7344',
          800: '#134c2d',
          900: '#092617',
        },
        accent: {
          50: '#fef5e7',
          100: '#fdebcf',
          200: '#fbd79f',
          300: '#f9c36f',
          400: '#f7af3f',
          500: '#F59E0B', // Warm Orange
          600: '#c47e09',
          700: '#935f07',
          800: '#623f04',
          900: '#312002',
        },
        danger: {
          50: '#fef2f2',
          100: '#fee2e2',
          200: '#fecaca',
          300: '#fca5a5',
          400: '#f87171',
          500: '#EF4444', // Red
          600: '#dc2626',
          700: '#b91c1c',
          800: '#991b1b',
          900: '#7f1d1d',
        },
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-in-out',
        'slide-up': 'slideUp 0.5s ease-out',
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(20px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
