// `npm run demo` — arranca a API e o frontend do modo demo num só terminal.
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('..', import.meta.url))
const python = ['backend/.venv/Scripts/python.exe', 'backend/.venv/bin/python']
  .map((path) => root + path)
  .find(existsSync)

if (!python) {
  console.error('Falta o ambiente Python. Ver "Experimentar em 2 minutos" no README.')
  process.exit(1)
}

const children = [
  spawn(python, ['demo/server.py'], { cwd: root, stdio: 'inherit' }),
  spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--config', 'demo/vite.config.js'], { cwd: root, stdio: 'inherit' })
]

function stop(code) {
  children.forEach((child) => child.kill())
  process.exit(code)
}

children.forEach((child) => child.on('exit', (code) => stop(code ?? 0)))
process.on('SIGINT', () => stop(0))
process.on('SIGTERM', () => stop(0))
