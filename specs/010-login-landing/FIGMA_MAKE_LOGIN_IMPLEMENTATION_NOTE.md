# Figma Make Login Frame — Implementation Note (T002 / T005)

**Source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`), `src/app/pages/auth/LoginPage.tsx`.

## Layout structure

- **Root**: `flex h-screen w-full overflow-hidden bg-white`.
- **Left panel**: `hidden lg:flex flex-col flex-1 bg-[#0d1f3c] relative overflow-hidden px-10 py-10`. Visible only on `lg` (1024px) and up.
- **Right panel**: `flex flex-col items-center justify-center w-full lg:w-[420px] xl:w-[480px] shrink-0 bg-white px-10 py-10`. Full width on small; fixed width on large.

## Colors (from design)

- Left panel background: `#0d1f3c`.
- Accent (badge, headline part, chart, focus, button): `#22c55e`; hover button `#16a34a`.
- Background circles (left): `bg-[#22c55e]/5`.
- Badge: `bg-[#22c55e]/15 border border-[#22c55e]/30`, text `#22c55e`.
- Left body text: white, white/60, white/40.
- Right panel: white bg; headings `text-gray-900`; subtext `text-gray-500`; labels `text-gray-600`; inputs border `border-gray-200`, focus `focus:border-[#22c55e] focus:ring-2 focus:ring-[#22c55e]/20`; button `bg-[#22c55e] hover:bg-[#16a34a]`.
- Error: `text-red-600 bg-red-50 border border-red-100`.

## Typography

- Left headline: `text-4xl` (2 lines), `fontWeight: 700`, white and `#22c55e`.
- Left body: `text-sm text-white/60 max-w-xs leading-relaxed`.
- Left stats label: `text-[10px] text-white/40 uppercase tracking-wide`; value `text-sm text-white font-semibold`.
- Left chart label: `text-xs text-white/40`; "Live" `text-xs text-[#22c55e]`.
- Left footer: `text-xs text-white/40`.
- Right title: `text-2xl text-gray-900`, `fontWeight: 700`.
- Right subtitle: `text-sm text-gray-500`.
- Right labels: `text-xs text-gray-600 mb-1.5`.
- Right inputs: `text-sm`, placeholder; `rounded-xl`, `py-2.5`, `pl-9 pr-3` (with icon).
- Right button: `text-sm`, `fontWeight: 600`.
- Sign-up line: `text-center text-xs text-gray-400` → replace with "Contact your administrator" (plain text, no link).

## Spacing

- Left: `px-10 py-10`, logo `mb-10`, badge `mb-6`, headline `mb-6`, body `mb-8`, stats `grid-cols-4 gap-3 mb-8`, chart `mb-8`, footer `mt-auto gap-6`.
- Right: `px-10 py-10`, mobile logo `mb-8 lg:hidden`, title `mb-1`, subtitle `mb-8`, form `space-y-4`, button `mt-2`, sign-up line `mt-6`. No demo box (removed per spec).

## Responsive

- Breakpoint: Tailwind `lg` (1024px). Left panel `hidden lg:flex`; right panel `w-full lg:w-[420px] xl:w-[480px]`.
- Mobile: only right panel; show logo in form area `mb-8 lg:hidden` (e.g. perceptiv logo for dark bg or use same asset).

## Left panel content (order)

1. Background circles (decorative).
2. Logo (project asset, e.g. perceptiv.svg — light variant on dark).
3. Badge: "Real-time Industrial Monitoring" with green dot.
4. Headline: "Intelligent Asset" / "Monitoring & Control" (green).
5. Body paragraph.
6. Stats grid (4 cols): placeholder or design values (Pressure, Temperature, Vibration, Sensors).
7. Chart: "Asset Health Trend" / "Live", bar chart placeholder.
8. Footer: Enterprise-grade Security, AI-Powered Analytics (with icons).

## Right panel content (order)

1. Mobile logo (visible only on small).
2. "Welcome back" (h2).
3. "Sign in to your Perceptiv account" (p).
4. Form: email (Mail icon), password (Lock icon, show/hide toggle), error area, Sign In button (ArrowRight icon when not loading).
5. Loading: disabled button + spinner (border spinner).
6. "Contact your administrator" only (no "Don't have an account?" / "Sign up"; no link). No demo credentials box.

## Allowed changes (per spec)

- Remove demo credentials box entirely.
- Replace "Sign up" with "Contact your administrator" (plain text, no link).
- Wire form to POST /api/v1/auth/login; store tokens; redirect to /platform.
- Use project logos from `frontend/src/assets/perceptiv.svg` (and perceptiv-icon.svg if needed).

## Icons (lucide-react)

Mail, Lock, Eye, EyeOff, ArrowRight, CheckCircle, Cpu. Use same sizes as design (e.g. 14 for inputs, 11 for footer).
