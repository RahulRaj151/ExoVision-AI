/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        space: {
          950: "#020208", // Deepest black-purple
          900: "#050515", // Base dark space
          800: "#0b0b26", // Deep space panel
          700: "#13133b", // Lighter space panel
          600: "#1c1c54", // Border space
          500: "#2a2a72", // Space glow
        },
        accent: {
          cyan: "#00f0ff", // Neon Cyan
          teal: "#00f5d4", // Electric Teal
          purple: "#9b5de5", // Electric Purple
          pink: "#f15bb5", // Neon Pink
        }
      },
      fontFamily: {
        sans: ["Outfit", "Inter", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      backgroundImage: {
        'space-gradient': "radial-gradient(circle at 50% 50%, #0a0a28 0%, #02020a 100%)",
        'nebula-gradient': "radial-gradient(circle at 20% 30%, rgba(155, 93, 229, 0.15) 0%, transparent 50%), radial-gradient(circle at 80% 70%, rgba(0, 240, 255, 0.1) 0%, transparent 50%)",
      },
      animation: {
        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(0, 240, 255, 0.2), 0 0 10px rgba(0, 240, 255, 0.2)' },
          '100%': { boxShadow: '0 0 20px rgba(0, 240, 255, 0.6), 0 0 30px rgba(0, 240, 255, 0.4)' },
        }
      },
      backdropBlur: {
        xs: "2px",
      }
    },
  },
  plugins: [],
}
