/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // UST / Enterprise Inspired Palette
        brand: {
          50: '#f0f7ff',
          100: '#e0effe',
          200: '#bae2fd',
          300: '#7cc8fc',
          400: '#38aaf7',
          500: '#0e8fe5',
          600: '#0270c2',
          700: '#03599e',
          800: '#074c82',
          900: '#0c406d',
          950: '#082949',
        }
      }
    },
  },
  plugins: [],
}
