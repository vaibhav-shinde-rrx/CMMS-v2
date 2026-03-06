import { createRouter, createRootRoute, createRoute, Outlet } from '@tanstack/react-router'
import { PlaceholderPublicPage } from './routes/index'
import { ProtectedStubPage } from './routes/protected'

const rootRoute = createRootRoute({
  component: () => (
    <div className="min-h-screen bg-white text-gray-900">
      <Outlet />
    </div>
  ),
})

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: PlaceholderPublicPage,
})

const protectedRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/protected',
  component: ProtectedStubPage,
})

const routeTree = rootRoute.addChildren([indexRoute, protectedRoute])

export const router = createRouter({ routeTree })

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}
