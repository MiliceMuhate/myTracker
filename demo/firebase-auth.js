// Modo demo: substitui 'firebase/auth' por um utilizador local já com sessão
// iniciada. Exporta só o que `src/` usa.
const user = {
  uid: 'demo-user',
  email: 'demo@exemplo.com',
  displayName: 'Utilizador Demo',
  photoURL: null,
  getIdToken: async () => 'demo'
}

const auth = { currentUser: user }
const listeners = new Set()

async function setUser(next) {
  auth.currentUser = next
  listeners.forEach((listener) => listener(next))
}

export const getAuth = () => auth
export class GoogleAuthProvider {}
export const signInWithEmailAndPassword = () => setUser(user)
export const createUserWithEmailAndPassword = () => setUser(user)
export const signInWithPopup = () => setUser(user)
export const signOut = () => setUser(null)

export function onAuthStateChanged(_auth, listener) {
  listeners.add(listener)
  queueMicrotask(() => listener(auth.currentUser))
  return () => listeners.delete(listener)
}
