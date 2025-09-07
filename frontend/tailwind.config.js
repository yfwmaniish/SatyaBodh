/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      // SatyaBodh Brand Colors - Inspired by Indian Heritage
      colors: {
        // Primary brand colors (inspired by saffron and truth)
        primary: {
          50: '#fef7ed',
          100: '#feecd4',
          200: '#fcd6a9',
          300: '#f9ba73',
          400: '#f59524', // Main orange/saffron
          500: '#ea7c00',
          600: '#db6502',
          700: '#b54d06',
          800: '#923f0c',
          900: '#78350f',
        },
        
        // Secondary colors (inspired by blue - truth and wisdom)
        secondary: {
          50: '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          300: '#93c5fd',
          400: '#60a5fa',
          500: '#3b82f6', // Main blue
          600: '#2563eb',
          700: '#1d4ed8',
          800: '#1e40af',
          900: '#1e3a8a',
        },
        
        // Success colors (inspired by green - nature and growth)
        success: {
          50: '#f0fdf4',
          100: '#dcfce7',
          200: '#bbf7d0',
          300: '#86efac',
          400: '#4ade80',
          500: '#22c55e', // Main green
          600: '#16a34a',
          700: '#15803d',
          800: '#166534',
          900: '#14532d',
        },
        
        // Warning colors (inspired by yellow - caution)
        warning: {
          50: '#fffbeb',
          100: '#fef3c7',
          200: '#fde68a',
          300: '#fcd34d',
          400: '#fbbf24',
          500: '#f59e0b', // Main yellow
          600: '#d97706',
          700: '#b45309',
          800: '#92400e',
          900: '#78350f',
        },
        
        // Error colors (inspired by red - danger and alerts)
        error: {
          50: '#fef2f2',
          100: '#fee2e2',
          200: '#fecaca',
          300: '#fca5a5',
          400: '#f87171',
          500: '#ef4444', // Main red
          600: '#dc2626',
          700: '#b91c1c',
          800: '#991b1b',
          900: '#7f1d1d',
        },
        
        // Neutral grays with warm undertones
        neutral: {
          50: '#fafaf9',
          100: '#f5f5f4',
          200: '#e7e5e4',
          300: '#d6d3d1',
          400: '#a8a29e',
          500: '#78716c',
          600: '#57534e',
          700: '#44403c',
          800: '#292524',
          900: '#1c1917',
        },
        
        // Cultural colors for UI modes
        beginner: {
          light: '#fef3c7', // Light yellow for simplicity
          main: '#f59e0b',
          dark: '#d97706',
        },
        standard: {
          light: '#dbeafe', // Light blue for standard
          main: '#3b82f6',
          dark: '#1d4ed8',
        },
        expert: {
          light: '#f3e8ff', // Light purple for advanced
          main: '#8b5cf6',
          dark: '#7c3aed',
        },
      },
      
      // Typography scale optimized for Indian languages
      fontFamily: {
        sans: [
          'Inter',
          'Noto Sans',
          'system-ui',
          '-apple-system',
          'BlinkMacSystemFont',
          'Segoe UI',
          'Roboto',
          'sans-serif'
        ],
        // Fonts for Indian languages
        hindi: ['Noto Sans Devanagari', 'system-ui', 'sans-serif'],
        punjabi: ['Noto Sans Gurmukhi', 'system-ui', 'sans-serif'],
        tamil: ['Noto Sans Tamil', 'system-ui', 'sans-serif'],
        telugu: ['Noto Sans Telugu', 'system-ui', 'sans-serif'],
        bengali: ['Noto Sans Bengali', 'system-ui', 'sans-serif'],
        gujarati: ['Noto Sans Gujarati', 'system-ui', 'sans-serif'],
        kannada: ['Noto Sans Kannada', 'system-ui', 'sans-serif'],
        malayalam: ['Noto Sans Malayalam', 'system-ui', 'sans-serif'],
        marathi: ['Noto Sans Devanagari', 'system-ui', 'sans-serif'],
        odia: ['Noto Sans Oriya', 'system-ui', 'sans-serif'],
        mono: ['Fira Code', 'JetBrains Mono', 'Consolas', 'monospace'],
      },
      
      // Extended spacing for accessibility
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '92': '23rem',
        '96': '24rem',
        '128': '32rem',
      },
      
      // Extended sizing
      width: {
        '18': '4.5rem',
        '88': '22rem',
        '92': '23rem',
        '96': '24rem',
        '128': '32rem',
      },
      
      height: {
        '18': '4.5rem',
        '88': '22rem',
        '92': '23rem',
        '96': '24rem',
        '128': '32rem',
      },
      
      // Border radius for modern UI
      borderRadius: {
        '4xl': '2rem',
        '5xl': '2.5rem',
        '6xl': '3rem',
      },
      
      // Box shadows for depth
      boxShadow: {
        'soft': '0 2px 15px -3px rgba(0, 0, 0, 0.07), 0 10px 20px -2px rgba(0, 0, 0, 0.04)',
        'medium': '0 4px 25px -5px rgba(0, 0, 0, 0.1), 0 20px 25px -5px rgba(0, 0, 0, 0.06)',
        'strong': '0 10px 40px -10px rgba(0, 0, 0, 0.15), 0 25px 50px -12px rgba(0, 0, 0, 0.25)',
        'glow-primary': '0 0 20px rgba(245, 149, 36, 0.3)',
        'glow-success': '0 0 20px rgba(34, 197, 94, 0.3)',
        'glow-error': '0 0 20px rgba(239, 68, 68, 0.3)',
      },
      
      // Animation and transitions
      animation: {
        'fade-in': 'fadeIn 0.5s ease-in-out',
        'fade-out': 'fadeOut 0.5s ease-in-out',
        'slide-in-right': 'slideInRight 0.3s ease-out',
        'slide-in-left': 'slideInLeft 0.3s ease-out',
        'slide-in-up': 'slideInUp 0.3s ease-out',
        'slide-in-down': 'slideInDown 0.3s ease-out',
        'bounce-gentle': 'bounceGentle 2s infinite',
        'pulse-gentle': 'pulseGentle 2s infinite',
        'wiggle': 'wiggle 1s ease-in-out infinite',
        'float': 'float 3s ease-in-out infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
      },
      
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        fadeOut: {
          '0%': { opacity: '1' },
          '100%': { opacity: '0' },
        },
        slideInRight: {
          '0%': { transform: 'translateX(100%)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        slideInLeft: {
          '0%': { transform: 'translateX(-100%)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        slideInUp: {
          '0%': { transform: 'translateY(100%)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        slideInDown: {
          '0%': { transform: 'translateY(-100%)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        bounceGentle: {
          '0%, 100%': { 
            transform: 'translateY(-5%)',
            animationTimingFunction: 'cubic-bezier(0.8,0,1,1)',
          },
          '50%': { 
            transform: 'none',
            animationTimingFunction: 'cubic-bezier(0,0,0.2,1)',
          },
        },
        pulseGentle: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.8' },
        },
        wiggle: {
          '0%, 100%': { transform: 'rotate(-3deg)' },
          '50%': { transform: 'rotate(3deg)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(245, 149, 36, 0.3)' },
          '100%': { boxShadow: '0 0 20px rgba(245, 149, 36, 0.6), 0 0 30px rgba(245, 149, 36, 0.4)' },
        },
      },
      
      // Extended line heights for better readability
      lineHeight: {
        'extra-loose': '2.5',
        '12': '3rem',
        '14': '3.5rem',
        '16': '4rem',
      },
      
      // Letter spacing for different languages
      letterSpacing: {
        'extra-wide': '0.1em',
      },
      
      // Backdrop filters
      backdropBlur: {
        '4xl': '72px',
      },
      
      // Grid template columns for complex layouts
      gridTemplateColumns: {
        '16': 'repeat(16, minmax(0, 1fr))',
        'sidebar': '250px 1fr',
        'sidebar-collapsed': '80px 1fr',
        'analysis': '1fr 300px',
        'chat': '1fr 350px',
      },
      
      // Z-index scale
      zIndex: {
        '60': '60',
        '70': '70',
        '80': '80',
        '90': '90',
        '100': '100',
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/typography'),
    require('@tailwindcss/aspect-ratio'),
    
    // Custom plugin for Indian UI patterns
    function({ addUtilities, theme }) {
      const newUtilities = {
        '.text-shadow-sm': {
          textShadow: '0 1px 2px rgba(0, 0, 0, 0.05)',
        },
        '.text-shadow': {
          textShadow: '0 2px 4px rgba(0, 0, 0, 0.1)',
        },
        '.text-shadow-lg': {
          textShadow: '0 4px 8px rgba(0, 0, 0, 0.15)',
        },
        
        // Traffic light indicators
        '.indicator-green': {
          '@apply bg-success-500 shadow-glow-success': {},
        },
        '.indicator-yellow': {
          '@apply bg-warning-500 shadow-glow-primary': {},
        },
        '.indicator-red': {
          '@apply bg-error-500 shadow-glow-error': {},
        },
        
        // Accessibility utilities
        '.focus-ring': {
          '@apply focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2': {},
        },
        '.focus-ring-inset': {
          '@apply focus:outline-none focus:ring-2 focus:ring-inset focus:ring-primary-500': {},
        },
        
        // High contrast mode support
        '.high-contrast': {
          '@apply contrast-125 saturate-150': {},
        },
        
        // RTL support utilities
        '.rtl-flip': {
          '[dir="rtl"] &': {
            transform: 'scaleX(-1)',
          },
        },
        
        // Cultural spacing (based on Indian design preferences)
        '.spacing-comfortable': {
          '@apply px-6 py-4 space-y-4': {},
        },
        '.spacing-compact': {
          '@apply px-4 py-2 space-y-2': {},
        },
        '.spacing-spacious': {
          '@apply px-8 py-6 space-y-6': {},
        },
      }
      
      addUtilities(newUtilities)
    },
  ],
  
  // Dark mode configuration
  darkMode: 'class',
  
  // Important prefix for specificity
  important: false,
}
