import { useState } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useAuth } from '@/contexts/AuthContext';

const STATS = [
  { label: 'Pressure', value: '42.7 PSI', trend: 'up' as const },
  { label: 'Temperature', value: '187°F', trend: 'up' as const },
  { label: 'Vibration', value: '0.12 mm/s', trend: 'down' as const },
  { label: 'Sensors', value: '231 Online', trend: 'up' as const },
];

const BAR_HEIGHTS = [30, 45, 38, 60, 52, 70, 65, 80, 72, 88, 76, 92, 85, 78, 90, 95, 82, 88];

// Minimal inline icons to match Figma Make design (no extra deps)
function IconMail() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <rect width="20" height="16" x="2" y="4" rx="2" />
      <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
    </svg>
  );
}
function IconLock() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <rect width="18" height="11" x="3" y="11" rx="2" ry="2" />
      <path d="M7 11V7a5 5 0 0 1 10 0v4" />
    </svg>
  );
}
function IconEye() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  );
}
function IconEyeOff() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <path d="M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49" />
      <path d="M14.084 14.158a3 3 0 0 1-4.242-4.242" />
      <path d="M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-4.43" />
      <path d="m2 2 20 20" />
    </svg>
  );
}
function IconArrowRight() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <path d="M5 12h14" />
      <path d="m12 5 7 7-7 7" />
    </svg>
  );
}
function IconCheck() {
  return (
    <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
      <path d="m9 11 3 3L22 4" />
    </svg>
  );
}
function IconCpu() {
  return (
    <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">
      <rect width="16" height="16" x="4" y="4" rx="2" ry="2" />
      <rect width="6" height="6" x="9" y="9" rx="1" />
      <path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2" />
    </svg>
  );
}

export function LoginPage() {
  const navigate = useNavigate();
  const { login, error, clearError } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [validationError, setValidationError] = useState('');

  const displayError = validationError || error;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    clearError();
    setValidationError('');

    const trimmedEmail = email.trim();
    const trimmedPassword = password.trim();

    if (!trimmedEmail) {
      setValidationError('Please enter your email address.');
      return;
    }
    if (!trimmedPassword) {
      setValidationError('Please enter your password.');
      return;
    }
    // Optional: basic email format
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(trimmedEmail)) {
      setValidationError('Please enter a valid email address.');
      return;
    }

    setLoading(true);
    const result = await login(trimmedEmail, trimmedPassword);
    setLoading(false);

    if (result.ok) {
      navigate({ to: '/platform' });
    }
  };

  return (
    <div className="flex h-screen w-full overflow-hidden bg-white">
      {/* Left Panel — visible on lg+ only (Figma Make) */}
      <div className="hidden lg:flex flex-col flex-1 bg-[#0d1f3c] relative overflow-hidden px-10 py-10">
        <div className="absolute top-[-80px] right-[-80px] w-[400px] h-[400px] rounded-full bg-[#22c55e]/5 pointer-events-none" />
        <div className="absolute bottom-[-100px] left-[-60px] w-[350px] h-[350px] rounded-full bg-[#22c55e]/5 pointer-events-none" />

        <div className="flex items-center gap-2 mb-10">
          <img src="/perceptiv.svg" alt="Perceptiv" className="h-8 w-auto" />
        </div>

        <div className="flex items-center gap-2 mb-6">
          <div className="flex items-center gap-1.5 bg-[#22c55e]/15 border border-[#22c55e]/30 rounded-full px-3 py-1">
            <span className="w-1.5 h-1.5 rounded-full bg-[#22c55e] animate-pulse" />
            <span className="text-[11px] text-[#22c55e] font-medium">Real-time Industrial Monitoring</span>
          </div>
        </div>

        <div className="mb-6">
          <h1 className="text-4xl text-white leading-tight mb-1 font-bold">Intelligent Asset</h1>
          <h1 className="text-4xl leading-tight font-bold text-[#22c55e]">Monitoring & Control</h1>
        </div>

        <p className="text-sm text-white/60 max-w-xs leading-relaxed mb-8">
          Monitor, analyze, and optimize your industrial assets with AI-powered insights. Real-time sensor data, predictive maintenance, and unified operations.
        </p>

        <div className="grid grid-cols-4 gap-3 mb-8">
          {STATS.map((s) => (
            <div key={s.label} className="bg-white/5 border border-white/10 rounded-xl p-3">
              <div className="flex items-center justify-between mb-1">
                <span className="text-[10px] text-white/40 uppercase tracking-wide">{s.label}</span>
                <span className={`w-1.5 h-1.5 rounded-full ${s.trend === 'up' ? 'bg-[#22c55e]' : 'bg-amber-400'}`} />
              </div>
              <div className="text-sm text-white font-semibold">{s.value}</div>
            </div>
          ))}
        </div>

        <div className="mb-8">
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs text-white/40">Asset Health Trend</span>
            <span className="text-xs text-[#22c55e]">Live</span>
          </div>
          <div className="flex items-end gap-1 h-16">
            {BAR_HEIGHTS.map((h, i) => (
              <div
                key={i}
                className="flex-1 rounded-sm bg-[#22c55e]"
                style={{
                  height: `${h}%`,
                  opacity: i >= BAR_HEIGHTS.length - 4 ? 1 : 0.3 + (i / BAR_HEIGHTS.length) * 0.5,
                }}
              />
            ))}
          </div>
        </div>

        <div className="mt-auto flex items-center gap-6 text-xs text-white/40">
          <div className="flex items-center gap-1.5">
            <span className="text-[#22c55e]"><IconCheck /></span>
            Enterprise-grade Security
          </div>
          <div className="flex items-center gap-1.5">
            <span className="text-[#22c55e]"><IconCpu /></span>
            AI-Powered Analytics
          </div>
        </div>
      </div>

      {/* Right Panel — form */}
      <div className="flex flex-col items-center justify-center w-full lg:w-[420px] xl:w-[480px] shrink-0 bg-white px-10 py-10">
        <div className="flex items-center gap-2 mb-8 lg:hidden">
          <img src="/perceptiv.svg" alt="Perceptiv" className="h-8 w-auto" />
        </div>

        <div className="w-full max-w-sm">
          <h2 className="text-2xl text-gray-900 mb-1 font-bold">Welcome back</h2>
          <p className="text-sm text-gray-500 mb-8">Sign in to your Perceptiv account</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs text-gray-600 mb-1.5">Email address</label>
              <div className="relative">
                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
                  <IconMail />
                </span>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => {
                    setEmail(e.target.value);
                    clearError();
                    setValidationError('');
                  }}
                  placeholder="Enter your email"
                  className="w-full pl-9 pr-3 py-2.5 text-sm border border-gray-200 rounded-xl bg-white outline-none focus:border-[#22c55e] focus:ring-2 focus:ring-[#22c55e]/20 transition-all"
                  autoComplete="email"
                  disabled={loading}
                />
              </div>
            </div>

            <div>
              <label className="block text-xs text-gray-600 mb-1.5">Password</label>
              <div className="relative">
                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
                  <IconLock />
                </span>
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => {
                    setPassword(e.target.value);
                    clearError();
                    setValidationError('');
                  }}
                  placeholder="Enter your password"
                  className="w-full pl-9 pr-10 py-2.5 text-sm border border-gray-200 rounded-xl bg-white outline-none focus:border-[#22c55e] focus:ring-2 focus:ring-[#22c55e]/20 transition-all"
                  autoComplete="current-password"
                  disabled={loading}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? <IconEyeOff /> : <IconEye />}
                </button>
              </div>
            </div>

            {displayError && (
              <div className="text-xs text-red-600 bg-red-50 border border-red-100 rounded-lg px-3 py-2">
                {displayError}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 py-2.5 bg-[#22c55e] hover:bg-[#16a34a] text-white text-sm rounded-xl transition-colors disabled:opacity-60 disabled:cursor-not-allowed mt-2 font-semibold"
            >
              {loading ? (
                <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <>
                  Sign In <IconArrowRight />
                </>
              )}
            </button>
          </form>

          <p className="text-center text-xs text-gray-400 mt-6">Contact your administrator</p>
        </div>
      </div>
    </div>
  );
}
