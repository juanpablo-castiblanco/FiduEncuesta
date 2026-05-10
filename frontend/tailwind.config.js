/** @type {import('tailwindcss').Config} */
/**
 * Paleta «Fidu / estilo Davivienda»: rojo corporativo (#E4002B) sobre blancos y grises neutros.
 * Texto principal sigue en slate para legibilidad; acentos vía `brand-*`.
 */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#fff1f2',
          100: '#ffe4e6',
          200: '#fecdd3',
          600: '#E4002B',
          700: '#c90026',
          800: '#9f001e',
          900: '#7a0418',
        },
      },
    },
  },
  plugins: [],
};
