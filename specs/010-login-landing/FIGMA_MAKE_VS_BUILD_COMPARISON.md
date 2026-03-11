# Figma Make Login vs. Build Comparison (010-login-landing)

**Design source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (login frame)  
**Implementation**: `frontend/src/pages/LoginPage.tsx`  
**Date**: 2026-03-10

## Purpose

This document compares the Figma Make login design (source of truth) with what was built so that layout, visuals, and behavior can be verified and any gaps tracked.

---

## Layout & structure

| Aspect | Figma Make design | Our build | Match |
|--------|-------------------|-----------|--------|
| Root | `flex h-screen w-full overflow-hidden bg-white` | Same | ✓ |
| Left panel | `hidden lg:flex flex-col flex-1 bg-[#0d1f3c] px-10 py-10` | Same | ✓ |
| Right panel | `flex flex-col items-center justify-center w-full lg:w-[420px] xl:w-[480px] shrink-0 bg-white px-10 py-10` | Same | ✓ |
| Responsive | Left visible lg+; right full width on small, fixed on large | Same (Tailwind `lg`) | ✓ |
| Mobile logo | Logo in form area when `lg:hidden` | Same (perceptiv.svg in right panel, `mb-8 lg:hidden`) | ✓ |

---

## Left panel content

| Element | Figma Make | Our build | Match |
|---------|------------|-----------|--------|
| Background circles | Two green/5 circles (top-right, bottom-left) | Same | ✓ |
| Logo | `<Logo size="sm" theme="light" />` | `<img src="/perceptiv.svg" />` (project asset) | ✓ (asset swap per spec) |
| Badge | "Real-time Industrial Monitoring" green pill | Same text and styling | ✓ |
| Headline | "Intelligent Asset" / "Monitoring & Control" (green) | Same, `font-bold`, `text-[#22c55e]` | ✓ |
| Body copy | Single paragraph white/60 | Same | ✓ |
| Stats grid | 4 cols: Pressure, Temperature, Vibration, Sensors | Same labels and values | ✓ |
| Chart | "Asset Health Trend" / "Live", bar chart | Same label and bar heights | ✓ |
| Footer | CheckCircle + "Enterprise-grade Security", Cpu + "AI-Powered Analytics" | Same; icons as inline SVG (green), text white/40 | ✓ |

---

## Right panel (form)

| Element | Figma Make | Our build | Match |
|---------|------------|-----------|--------|
| Title | "Welcome back" (text-2xl, font 700) | Same | ✓ |
| Subtitle | "Sign in to your Perceptiv account" | Same | ✓ |
| Email field | Label "Email address", Mail icon left, placeholder "Enter your email", rounded-xl, focus green | Same; Mail as inline SVG | ✓ |
| Password field | Label "Password", Lock icon, show/hide (Eye/EyeOff), placeholder "Enter your password" | Same | ✓ |
| Error block | Red text, red-50 bg, red-100 border | Same | ✓ |
| Submit button | Full width, green bg, "Sign In" + ArrowRight, disabled state, spinner when loading | Same; loading = disabled + spinner | ✓ |
| Sign-up line | "Don't have an account? Sign up" (link) | **Replaced** with "Contact your administrator" (plain text, no link) per spec | ✓ (allowed change) |
| Demo credentials box | Amber box with test accounts | **Removed** per spec | ✓ (allowed change) |

---

## Behavior & wiring

| Aspect | Figma Make | Our build | Match |
|--------|------------|-----------|--------|
| Form submit | `login(email, password)` then `navigate("/platform")` | AuthContext `login()` (POST /api/v1/auth/login), then `navigate({ to: '/platform' })` | ✓ |
| Token storage | N/A (mock) | access_token + refresh_token (when returned) in sessionStorage | ✓ |
| Loading state | `setLoading(true)`; spinner in button; disable button | Same | ✓ |
| Error message | Generic "Invalid email or password. Please try again." | Same; plus validation messages for empty/invalid email | ✓ |
| Validation | Non-empty email/password | Non-empty + basic email format | ✓ |
| Authenticated user on /login | N/A | Redirect to /platform (router beforeLoad) | ✓ |

---

## Colors & typography

| Token / use | Figma Make | Our build | Match |
|-------------|------------|-----------|--------|
| Left bg | `#0d1f3c` | `bg-[#0d1f3c]` | ✓ |
| Accent / green | `#22c55e`, hover `#16a34a` | Same | ✓ |
| Right heading | gray-900, font 700 | Same | ✓ |
| Right subtitle | gray-500 | Same | ✓ |
| Input border/focus | gray-200; focus #22c55e, ring #22c55e/20 | Same | ✓ |
| Button | bg-[#22c55e], hover bg-[#16a34a] | Same | ✓ |

---

## Allowed changes (per spec)

- **Demo credentials box**: Removed in build. ✓  
- **Sign up**: Replaced with "Contact your administrator" (plain text, no link). ✓  
- **API wiring**: Form calls AuthContext → POST /api/v1/auth/login; tokens stored; redirect to /platform. ✓  
- **Logo**: Using project assets (`/perceptiv.svg` from public, or could use `frontend/src/assets/perceptiv.svg`). ✓  

---

## Deliberate differences

- **Icons**: Figma Make uses `lucide-react` (Mail, Lock, Eye, EyeOff, ArrowRight, CheckCircle, Cpu). Our build uses minimal inline SVGs with the same semantics and approximate size so we don’t add a dependency. Constitution names Lucide as the icon library; adding `lucide-react` later would align the login page with the design system.
- **Logo component**: Design uses a `<Logo size="sm" theme="light" />` component. We use `<img src="/perceptiv.svg" />` (and same in right panel for mobile) from project assets. Visual hierarchy and placement match.

---

## Summary

- **Layout**: Two-panel layout and responsive behavior (left hidden below `lg`, right panel sizing) match the Figma Make login frame.  
- **Content**: Left panel (badge, headline, copy, stats, chart, footer) and right panel (title, subtitle, form, sign-up line) match except for the two allowed changes (no demo box, “Contact your administrator” instead of “Sign up”).  
- **Behavior**: Submit → login API, token storage (access + refresh), redirect to `/platform`, loading state, and generic error handling are implemented and match the spec.  
- **Validation**: Empty and invalid-email validation added; messages are inline/summary as in the spec.

Use this document to do a quick visual and behavioral check (e.g. open `/login`, resize across `lg`, submit valid/invalid credentials) and to add or adjust E2E tests if needed.
