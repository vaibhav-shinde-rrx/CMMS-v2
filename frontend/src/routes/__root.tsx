import { createRootRoute, Outlet } from '@tanstack/react-router';
import { AuthProvider } from '@/contexts/AuthContext';

export const Route = createRootRoute({
  component: RootComponent,
});

function RootComponent() {
  return (
    <AuthProvider>
      <div className="min-h-screen bg-white text-gray-900">
        <Outlet />
      </div>
    </AuthProvider>
  );
}
