import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': '/src',
    },
  },
  build: {
    rollupOptions: {
      input: 'index.html', // Ensure Vite includes index.html in the build
    },
  },
  base: './', // Fix paths in the build output
})
