import { mergeConfig } from 'vite'
import { fileURLToPath } from 'node:url'
import base from '../vite.config.js'

const local = (file) => fileURLToPath(new URL(file, import.meta.url))
const apiPort = process.env.DEMO_API_PORT || '8010'
const webPort = Number(process.env.DEMO_WEB_PORT || 5180)

// A app real, só com o Firebase trocado por um utilizador local.
export default mergeConfig(base, {
  root: local('..'),
  cacheDir: local('../node_modules/.vite-demo'),
  define: { 'import.meta.env.VITE_API_URL': JSON.stringify(`http://localhost:${apiPort}`) },
  resolve: {
    alias: {
      'firebase/app': local('./firebase-app.js'),
      'firebase/auth': local('./firebase-auth.js')
    }
  },
  server: { port: webPort, strictPort: true }
})
