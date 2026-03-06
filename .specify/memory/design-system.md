# Design System — Regal Rexnord / Perceptiv Theme

This file lives in `.specify/memory/` and is read by AI agents alongside the constitution. It defines the visual language, color palette, typography, spacing, component patterns, and accessibility standards for the frontend. All frontend code — React components, pages, Tailwind config, and shadcn/ui customizations — MUST comply with this design system.

> **Authority**: The constitution (Principle II, V) governs architecture. This file governs visual design. If a frontend spec or plan does not reference this file, it is incomplete.

---

## 1. Brand Identity

| Property | Value |
|---|---|
| **Brand** | Regal Rexnord / Perceptiv |
| **Personality** | Reliable, intelligent, modern industrial — enterprise-grade but approachable |
| **Visual tone** | Clean, minimal, data-dense, professional |
| **Avoid** | Playful / casual aesthetics, heavy gradients, decorative illustrations, rounded "bubbly" shapes |

---

## 2. Color Palette

### 2.1 Core Colors

| Role | Name | Hex | Tailwind Token | Usage |
|---|---|---|---|---|
| **Primary** | Navy Blue | `#0A2240` | `primary` | Headers, nav, primary buttons, active sidebar |
| **Primary Light** | Steel Blue | `#1B3A5C` | `primary-light` | Hover states on primary, secondary nav |
| **Primary Dark** | Midnight | `#061728` | `primary-dark` | Focus rings, pressed states |
| **Accent** | Perceptiv Green | `#4CAF50` | `accent` | CTAs, active states, success indicators, toggles |
| **Accent Light** | Leaf Green | `#66BB6A` | `accent-light` | Hover on accent buttons |
| **Accent Dark** | Forest Green | `#388E3C` | `accent-dark` | Pressed accent, active links |

### 2.2 Neutrals

| Role | Name | Hex | Tailwind Token | Usage |
|---|---|---|---|---|
| **Background** | White | `#FFFFFF` | `background` | Page background |
| **Surface** | Light Gray | `#F8F9FA` | `surface` | Cards, panels, table rows (alternating) |
| **Border** | Silver | `#E2E8F0` | `border` | Card borders, dividers, input borders |
| **Border Hover** | Slate | `#CBD5E1` | `border-hover` | Input focus borders |
| **Muted Text** | Gray | `#64748B` | `muted` | Secondary text, placeholders, captions |
| **Body Text** | Charcoal | `#1E293B` | `foreground` | Primary body text |
| **Heading Text** | Near Black | `#0F172A` | `foreground-strong` | Headings, emphasis |

### 2.3 Semantic Colors

| Role | Hex | Tailwind Token | Usage |
|---|---|---|---|
| **Success** | `#16A34A` | `success` | Success toasts, positive badges |
| **Warning** | `#D97706` | `warning` | Warning alerts, caution badges |
| **Error** | `#DC2626` | `error` | Error messages, destructive actions |
| **Info** | `#2563EB` | `info` | Informational alerts, help text |

### 2.4 Tailwind Configuration

```js
// tailwind.config.js — extend the theme with brand tokens
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#0A2240',
          light: '#1B3A5C',
          dark: '#061728',
          50: '#E8EDF3',
          100: '#C5D1E0',
          200: '#9EB3CA',
          300: '#7795B4',
          400: '#5A7FA3',
          500: '#3D6892',
          600: '#2D5278',
          700: '#1B3A5C',
          800: '#0A2240',
          900: '#061728',
        },
        accent: {
          DEFAULT: '#4CAF50',
          light: '#66BB6A',
          dark: '#388E3C',
          50: '#E8F5E9',
          100: '#C8E6C9',
          200: '#A5D6A7',
          300: '#81C784',
          400: '#66BB6A',
          500: '#4CAF50',
          600: '#43A047',
          700: '#388E3C',
          800: '#2E7D32',
          900: '#1B5E20',
        },
        surface: '#F8F9FA',
        foreground: {
          DEFAULT: '#1E293B',
          strong: '#0F172A',
        },
        muted: '#64748B',
        success: '#16A34A',
        warning: '#D97706',
        error: '#DC2626',
        info: '#2563EB',
      },
    },
  },
};
```

### 2.5 Accessibility (WCAG 2.1 AA)

| Combination | Contrast Ratio | Pass? |
|---|---|---|
| Navy `#0A2240` on White `#FFFFFF` | **15.5:1** | ✅ AAA |
| Perceptiv Green `#4CAF50` on White `#FFFFFF` | **3.2:1** | ❌ Fail for small text |
| Perceptiv Green `#4CAF50` on Navy `#0A2240` | **4.9:1** | ✅ AA (large text) |
| Forest Green `#388E3C` on White `#FFFFFF` | **4.8:1** | ✅ AA |
| Charcoal `#1E293B` on White `#FFFFFF` | **13.6:1** | ✅ AAA |
| Charcoal `#1E293B` on Light Gray `#F8F9FA` | **12.8:1** | ✅ AAA |
| White `#FFFFFF` on Navy `#0A2240` | **15.5:1** | ✅ AAA |
| White `#FFFFFF` on Perceptiv Green `#388E3C` | **4.8:1** | ✅ AA |

> **Rule**: Perceptiv Green (`#4CAF50`) MUST NOT be used as text color on white backgrounds (fails AA). Use it for filled buttons, badges, icons, or borders only. For green text on white, use Forest Green (`#388E3C`) which passes AA.

---

## 3. Typography

### 3.1 Font Stack

```css
/* Primary — used for all UI text */
--font-sans: 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;

/* Monospace — used for code, data tables with numeric alignment */
--font-mono: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
```

**Loading**: Import Inter from Google Fonts (weights: 400, 500, 600, 700). Segoe UI is the system fallback on Windows.

### 3.2 Type Scale

| Element | Size | Weight | Line Height | Letter Spacing | Tailwind Class |
|---|---|---|---|---|---|
| **H1** (page title) | 30px / 1.875rem | 700 (bold) | 1.2 | -0.025em | `text-3xl font-bold tracking-tight` |
| **H2** (section) | 24px / 1.5rem | 600 (semi) | 1.25 | -0.02em | `text-2xl font-semibold tracking-tight` |
| **H3** (card title) | 20px / 1.25rem | 600 (semi) | 1.3 | -0.01em | `text-xl font-semibold` |
| **H4** (sub-section) | 16px / 1rem | 600 (semi) | 1.4 | normal | `text-base font-semibold` |
| **Body** | 14px / 0.875rem | 400 (regular) | 1.5 | normal | `text-sm` |
| **Body Large** | 16px / 1rem | 400 (regular) | 1.5 | normal | `text-base` |
| **Caption / Muted** | 12px / 0.75rem | 400 (regular) | 1.4 | 0.01em | `text-xs text-muted` |
| **Label** | 14px / 0.875rem | 500 (medium) | 1.4 | 0.01em | `text-sm font-medium` |
| **Code / Mono** | 13px / 0.8125rem | 400 (regular) | 1.6 | normal | `text-[13px] font-mono` |

> **Rule**: Base font size is 14px (enterprise data-dense UI). Use 16px (`text-base`) for landing pages or content-heavy views only.

---

## 4. Spacing & Layout

### 4.1 Spacing Scale

Use Tailwind's default 4px base scale. Key semantic spacings:

| Usage | Value | Tailwind |
|---|---|---|
| Inline element gap | 4px | `gap-1` |
| Icon-to-label gap | 8px | `gap-2` |
| Input internal padding | 8px 12px | `px-3 py-2` |
| Card internal padding | 16px–24px | `p-4` to `p-6` |
| Section gap | 24px–32px | `gap-6` to `gap-8` |
| Page side margins | 24px–32px | `px-6` to `px-8` |
| Page max width | 1440px | `max-w-[1440px]` |

### 4.2 Layout Patterns

| Pattern | Description |
|---|---|
| **Shell** | Fixed sidebar (240px, collapsible to 64px icon-only) + top header (56px) + scrollable content area |
| **Content area** | Full width inside shell, max-width 1440px, centered with auto margins |
| **Grid** | CSS Grid or Tailwind `grid` for dashboards — 12-column base, responsive breakpoints |
| **Data density** | Tables and data views should feel dense but readable — 14px font, 40px–48px row height, minimal whitespace between rows |

### 4.3 Responsive Breakpoints

Use Tailwind defaults:

| Name | Min Width | Usage |
|---|---|---|
| `sm` | 640px | Mobile landscape |
| `md` | 768px | Tablet portrait |
| `lg` | 1024px | Small desktop / tablet landscape |
| `xl` | 1280px | Standard desktop |
| `2xl` | 1536px | Wide desktop |

> **Rule**: The app is desktop-first (enterprise users). Mobile responsiveness is required but secondary — sidebar collapses, tables scroll horizontally.

---

## 5. Component Patterns

### 5.1 Cards

```
Background:   white (#FFFFFF)
Border:       1px solid #E2E8F0
Border radius: 8px (rounded-lg)
Shadow:       0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04)  →  shadow-sm
Padding:      16px–24px (p-4 to p-6)
Hover:        shadow-md (if interactive / clickable)
```

Tailwind: `bg-white border border-border rounded-lg shadow-sm p-4 hover:shadow-md transition-shadow`

### 5.2 Buttons

| Variant | Background | Text | Border | Usage |
|---|---|---|---|---|
| **Primary** | Navy `#0A2240` | White | none | Main actions (Save, Submit) |
| **Accent / CTA** | Green `#4CAF50` | White | none | Call-to-action (Start, Activate, Create) |
| **Secondary** | White | Navy `#0A2240` | 1px Navy | Secondary actions (Cancel, Back) |
| **Ghost** | Transparent | Navy `#0A2240` | none | Tertiary actions, inline actions |
| **Destructive** | Error `#DC2626` | White | none | Delete, Remove |

All buttons:
- Border radius: 8px (`rounded-lg`)
- Height: 36px (default), 40px (lg), 32px (sm)
- Font: 14px medium (`text-sm font-medium`)
- Transition: `transition-colors duration-150`
- Disabled: `opacity-50 cursor-not-allowed`
- Focus: `ring-2 ring-primary-dark ring-offset-2`

### 5.3 Inputs & Forms

```
Height:        40px (h-10)
Padding:       8px 12px (px-3 py-2)
Border:        1px solid #E2E8F0
Border radius: 8px (rounded-lg)
Font:          14px regular
Focus:         border-primary ring-2 ring-primary/20
Error:         border-error ring-2 ring-error/20
Label:         text-sm font-medium text-foreground, placed above input with 4px gap
Help text:     text-xs text-muted, below input with 4px gap
Error text:    text-xs text-error, replaces help text on validation failure
```

### 5.4 Tables (Data-Dense)

```
Header row:    bg-surface text-xs font-semibold text-muted uppercase tracking-wider
Body row:      h-10 to h-12, text-sm text-foreground
Alternating:   even:bg-surface (subtle stripe)
Row hover:     hover:bg-primary-50
Border:        border-b border-border (horizontal lines only)
Pagination:    bottom-right, compact style
Sorting:       Chevron icons in header, active sort highlighted with accent
```

### 5.5 Sidebar Navigation

```
Width:         240px expanded, 64px collapsed (icon-only)
Background:    Navy #0A2240
Text:          White, opacity-80 for inactive items
Active item:   bg-primary-light with left accent bar (3px, Perceptiv Green)
Hover:         bg-primary-light/50
Icons:         Lucide, 20px, stroke-width 1.5
Sections:      Uppercase label (text-xs tracking-wider opacity-50) with 16px top margin
Collapse:      Toggle button at bottom, smooth width transition (duration-200)
```

### 5.6 Top Header Bar

```
Height:        56px (h-14)
Background:    White
Border:        border-b border-border
Content:       Breadcrumb (left), search (center, optional), user avatar + dropdown (right)
Shadow:        none (border only)
```

### 5.7 Badges & Status Indicators

| Variant | Background | Text | Usage |
|---|---|---|---|
| **Success** | `success/10` | `success` | Active, Online, Passed |
| **Warning** | `warning/10` | `warning` | Pending, Expiring |
| **Error** | `error/10` | `error` | Failed, Offline, Blocked |
| **Info** | `info/10` | `info` | In Progress, New |
| **Neutral** | `surface` | `muted` | Draft, Archived |

All badges: `text-xs font-medium px-2.5 py-0.5 rounded-full`

### 5.8 Toasts & Notifications

Use shadcn/ui `toast` (Sonner). Position: bottom-right. Auto-dismiss: 5 seconds. Include semantic icon (Lucide) matching the toast type (success, warning, error, info).

### 5.9 Modals & Dialogs

Use shadcn/ui `Dialog`. Max width: `sm:max-w-lg`. Overlay: `bg-black/50 backdrop-blur-sm`. Border radius: 12px (`rounded-xl`). Padding: 24px.

---

## 6. Icons

| Property | Value |
|---|---|
| **Library** | Lucide React (`lucide-react`) |
| **Default size** | 20px (`w-5 h-5`) for UI elements, 16px for inline, 24px for emphasis |
| **Stroke width** | 1.5 (default Lucide) |
| **Color** | Inherits `currentColor` — matches text context |
| **Alignment** | Vertically centered with adjacent text (`items-center`) |

> **Rule**: MUST NOT use icons from other libraries (Heroicons, Font Awesome, etc.) — Lucide only, for visual consistency.

---

## 7. Motion & Transitions

| Property | Duration | Easing | Usage |
|---|---|---|---|
| **Color / opacity** | 150ms | `ease-in-out` | Button hover, link hover |
| **Shadow** | 200ms | `ease-in-out` | Card hover |
| **Sidebar collapse** | 200ms | `ease-in-out` | Width transition |
| **Modal enter** | 200ms | `ease-out` | Fade + scale in |
| **Modal exit** | 150ms | `ease-in` | Fade + scale out |
| **Toast slide** | 300ms | spring | Sonner default |

> **Rule**: No heavy animations. This is an enterprise data tool — transitions should feel snappy and purposeful, never decorative.

---

## 8. Dark Mode

Dark mode is **deferred** — not in scope for Phase 0. When implemented:

- Use CSS custom properties (already supported by shadcn/ui theming).
- Navy primary becomes lighter; background inverts to `#0F172A`; surface to `#1E293B`.
- Accent green remains the same.
- All color tokens MUST support both modes via `dark:` Tailwind variants.

---

## 9. shadcn/ui Configuration

The project uses shadcn/ui as the component foundation. Customize the following during init:

```json
{
  "style": "default",
  "tailwind": {
    "config": "tailwind.config.js",
    "css": "src/index.css",
    "baseColor": "slate",
    "cssVariables": true
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils"
  }
}
```

Override shadcn/ui CSS variables in `src/index.css` to match the brand palette (navy primary, green accent). Refer to section 2.4 for exact values.

---

## 10. Do's and Don'ts

### Do

- Use the navy + green palette consistently — no ad-hoc colors.
- Keep data views dense and scannable — small fonts, tight rows, lots of information above the fold.
- Use semantic colors for status (success / warning / error / info) — never use raw red/green/yellow.
- Ensure all interactive elements have visible focus indicators (ring-2).
- Test contrast ratios when placing text on colored backgrounds.
- Use Lucide icons exclusively.
- Follow the card pattern (shadow-sm, rounded-lg, border) for all contained content blocks.

### Don't

- Don't use Perceptiv Green (`#4CAF50`) as text on white backgrounds (fails WCAG AA).
- Don't use gradients, background patterns, or decorative SVGs.
- Don't use more than 2 font weights on a single view (regular + semibold, or regular + bold).
- Don't center-align body text — always left-align for data-dense layouts.
- Don't use circular avatars larger than 40px in headers; keep the UI compact.
- Don't add animations beyond the transitions defined in section 7.
- Don't mix icon libraries — Lucide only.

---

## 11. Reference Links

| Resource | URL |
|---|---|
| shadcn/ui docs | https://ui.shadcn.com |
| Lucide icons | https://lucide.dev |
| Inter font | https://fonts.google.com/specimen/Inter |
| Tailwind CSS docs | https://tailwindcss.com/docs |
| WCAG contrast checker | https://webaim.org/resources/contrastchecker/ |

---

**Version**: 1.0.0 | **Last Updated**: 2026-02-25
