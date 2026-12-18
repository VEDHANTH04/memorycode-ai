import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'

const Dashboard = lazy(() => import('./pages/Dashboard'))
const Workspace = lazy(() => import('./pages/Workspace'))
const Memories = lazy(() => import('./pages/Memories'))
const Demo = lazy(() => import('./pages/Demo'))

function DeferredPage({ children }) {
  return (
    <Suspense fallback={<div className="flex min-h-[60vh] items-center justify-center text-sm text-zinc-600">Loading workspace…</div>}>
      {children}
    </Suspense>
  )
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<DeferredPage><Dashboard /></DeferredPage>} />
        <Route path="review" element={<DeferredPage><Workspace /></DeferredPage>} />
        <Route path="memories" element={<DeferredPage><Memories /></DeferredPage>} />
        <Route path="demo" element={<DeferredPage><Demo /></DeferredPage>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
