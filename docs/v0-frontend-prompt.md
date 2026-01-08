# SBaaS Frontend - v0 Prompt

Copy the prompt below into v0.dev to generate the frontend.

---

## 🚀 MAIN PROMPT (Copy This)

```
Build a comprehensive enterprise AI agent sandbox management platform with the following screens and components:

## PRODUCT SURFACE

### 1. Dashboard (Home)
- Hero stats row: Active Sandboxes (with spark line), Running Agents (animated counter), Total Runs Today, Average Completion Rate (circular progress)
- Real-time activity feed showing: agent actions, tool executions, environment events with timestamps and status badges
- Quick actions panel: "New Sandbox", "Deploy Agent", "View Traces"
- Resource utilization chart: CPU, Memory, Network I/O over last 24h using area charts with gradient fills
- Top performing agents leaderboard with avatar, name, success rate progress bar, and total runs

### 2. Sandboxes Management
- Grid/List toggle view of sandbox cards
- Each sandbox card shows: name, status badge (Running/Stopped/Failed with pulse animation), environment template icon (Banking/Healthcare/Legal/E-commerce), isolation level indicator (L1-L4), resource usage mini-bars, created date, action dropdown (Start/Stop/Clone/Delete)
- Floating "Create Sandbox" button opening a multi-step modal wizard:
  - Step 1: Name & Description
  - Step 2: Select Environment Template (visual cards with icons)
  - Step 3: Configure Resources (sliders for CPU, Memory, Disk)
  - Step 4: Set Isolation Level with security explanation tooltips
  - Step 5: Review & Create with animated confirmation
- Sandbox detail drawer sliding from right showing: live logs terminal, resource graphs, connected agents list, execution history timeline

### 3. Agents Studio
- Agent cards in masonry layout showing: agent name, type badge (ReAct/Planner/Graph), assigned tools as small icons, model info, last active timestamp
- Agent creation wizard modal:
  - Select architecture type with visual comparison cards explaining each
  - Configure model (dropdown with Mistral/GPT-4/Claude options)
  - System prompt editor with syntax highlighting
  - Tool selection with checkboxes and permission indicators
  - Memory configuration sliders
- Agent detail page with:
  - Left: Configuration panel (collapsible sections)
  - Center: Live reasoning visualization showing thought chain bubbles connected by animated lines
  - Right: Tool usage stats and memory inspector

### 4. Runs & Execution
- Data table with columns: Run ID (monospace), Sandbox, Agent, Status (animated badge), Steps, Duration, Tokens Used, Started At
- Status filter tabs: All, Running, Completed, Failed
- Expandable rows showing execution steps timeline
- Click to open full trace view:
  - Vertical timeline with alternating left/right step cards
  - Each step shows: Phase (Observe/Think/Plan/Act/Reflect), Duration, Token count
  - Collapsible JSON viewer for inputs/outputs
  - Tool call highlighting with success/failure indicators
  - Memory operations sidebar

### 5. Environment Templates Gallery
- Visual gallery of environment templates as large cards:
  - Banking Operations (vault icon) - fraud detection, transactions
  - Healthcare (medical cross icon) - patient diagnostics
  - Customer Support (headset icon) - ticket resolution
  - E-commerce (shopping cart icon) - order management
  - Legal Contracts (scale icon) - document analysis
  - DevOps (terminal icon) - infrastructure management
  - HR Recruitment (people icon) - candidate screening
  - Financial Trading (chart icon) - market analysis
- Each card shows: template name, description, available actions list, difficulty rating, "Use Template" button
- Template detail modal with full documentation and sample scenarios

### 6. Observability Center
- Three-column layout:
  - Left: Trace explorer tree with search and filters
  - Center: Selected trace waterfall visualization with span durations as horizontal bars
  - Right: Span details panel with attributes, events, logs
- Metrics dashboard tab:
  - KPI cards: Avg Response Time, Error Rate, Throughput, Active Sessions
  - Time series charts with range selector
  - Tool execution heatmap by hour
- Replay tab:
  - Video player-like controls: Play, Pause, Step Forward, Step Back, Speed selector
  - State diff viewer showing before/after JSON comparison with highlighting
  - Timeline scrubber with step markers

### 7. Settings & Configuration
- Tabbed interface: General, API Keys, Team, Billing, Security
- API Keys section: table of keys with masked values, copy button, revoke action, "Generate New Key" button
- Team section: member list with roles (Admin/Developer/Viewer), invite modal with email input and role selector
- Security: audit log table, session management, 2FA toggle

### 8. Global Navigation
- Collapsible sidebar with:
  - Logo at top (animated on hover)
  - Navigation items with icons: Dashboard, Sandboxes, Agents, Runs, Templates, Observability, Settings
  - Active state with left accent bar and background highlight
  - Collapse to icon-only mode with tooltip labels
  - User avatar and dropdown at bottom (Profile, Theme Toggle, Logout)
- Top bar with:
  - Breadcrumb navigation
  - Global search with command palette (Cmd+K) showing recent items and quick actions
  - Notification bell with badge count and dropdown
  - Theme toggle (Light/Dark/System)

## CONTEXT OF USE

Used by:
- **Platform Engineers** managing AI agent deployments across enterprise environments
- **AI Researchers** experimenting with agent architectures and behaviors
- **Operations Teams** monitoring agent performance and debugging failures
- **Enterprise Clients** running agents in regulated industries (banking, healthcare)

When:
- Throughout the workday on large desktop monitors (1920x1080+)
- During incident response when agents fail (needs clear error visibility)
- In demos to stakeholders (needs to look impressive and professional)
- During development cycles (needs quick iteration and testing)

To:
- Deploy and manage isolated sandbox environments
- Configure and fine-tune AI agent behaviors
- Monitor real-time agent execution with full observability
- Debug failures using execution traces and replay
- Ensure compliance through audit logs and access controls

## CONSTRAINTS & DESIGN SPECIFICATIONS

### Visual Design
- **Color Palette**: 
  - Primary: Deep indigo (#4F46E5) for actions
  - Success: Emerald (#10B981)
  - Warning: Amber (#F59E0B)
  - Error: Rose (#F43F5E)
  - Neutral: Slate grays for backgrounds and text
- **Dark Mode**: Full dark theme with slate-900 backgrounds, subtle borders, and adjusted contrast
- **Typography**: Inter or Geist font, clear hierarchy with semibold headings
- **Spacing**: Generous padding (p-6 for cards), 8px grid system
- **Borders**: Subtle borders (border-slate-200 light, border-slate-700 dark), rounded-xl for cards
- **Shadows**: Subtle layered shadows for depth (shadow-sm to shadow-lg)

### Component Library
- Use shadcn/ui components: Card, Button, Badge, Dialog, Sheet, Tabs, Command, Sonner (toasts), Data Table
- Use Lucide React icons throughout
- Use Recharts for all charts with custom theming
- Use Framer Motion for:
  - Page transitions (fade + slide)
  - Card hover effects (subtle lift)
  - Loading skeletons with shimmer
  - Status badge pulse animations
  - Sidebar collapse animation
  - Modal enter/exit animations

### Interactions
- All buttons have hover and active states
- Form inputs have focus rings matching primary color
- Tables have row hover highlighting
- Tooltips on icon-only buttons
- Loading states with skeletons, never spinners
- Toast notifications for all actions (success/error)
- Optimistic UI updates where possible

### Responsiveness
- Desktop-first (minimum 1280px width)
- Sidebar collapses to icons on medium screens
- Cards stack on smaller viewports
- Data tables become horizontally scrollable

### Data Visualization
- Consistent chart styling across all views
- Animated chart entries on mount
- Interactive tooltips on hover
- Legend placement below charts
- Gradient fills on area charts
- Rounded corners on bar charts

### Accessibility
- Proper heading hierarchy
- ARIA labels on interactive elements
- Keyboard navigation support
- Focus visible indicators
- Sufficient color contrast (WCAG AA)

### Technical
- Next.js 14 App Router structure
- TypeScript throughout
- React Server Components where appropriate
- Client components for interactivity
- Zustand or Jotai for client state
- React Query patterns for data fetching (mock data is fine)
- Proper loading.tsx and error.tsx boundaries

Make this feel like a polished, enterprise-grade SaaS product that would impress a Series B investor or Fortune 500 client. The interface should convey trust, capability, and cutting-edge technology. Every interaction should feel smooth and intentional. The design should be modern but not trendy—it should feel like it will age well.
```

---

## 📝 ITERATION PROMPTS

After initial generation, use these follow-up prompts to refine:

### Add Real-Time Features
```
Add WebSocket-style real-time updates:
- Sandbox cards should show live status changes with smooth transitions
- The activity feed should auto-update with new items sliding in from top
- Resource charts should animate new data points
- Add a subtle connection status indicator in the top bar
```

### Enhance Agent Visualization
```
Create an advanced agent reasoning visualization:
- Show the agent's thought process as connected bubbles in a horizontal flow
- Each bubble has an icon for the phase (eye for Observe, brain for Think, clipboard for Plan, zap for Act, mirror for Reflect)
- Animate connections between bubbles with a flowing line
- Clicking a bubble expands it to show full content
- Add a mini-map for long reasoning chains
```

### Add Onboarding Flow
```
Create a first-time user onboarding experience:
- Full-screen welcome modal with product illustration
- 4-step guided tour using spotlight overlays
- Step 1: "Create your first sandbox" pointing to the button
- Step 2: "Deploy an agent" showing the agents section
- Step 3: "Monitor execution" highlighting the runs table
- Step 4: "Explore templates" showing the gallery
- Skip and progress indicators
- Confetti animation on completion
```

### Improve Empty States
```
Design compelling empty states for:
- No sandboxes: Illustration of containers, "Create your first sandbox" CTA, quick start tips
- No agents: Robot illustration, "Build your first agent" CTA, architecture comparison cards
- No runs: Rocket illustration, "Start your first run" CTA, link to documentation
- No search results: Magnifying glass, "No results found", suggestion chips
Each should have a subtle gradient background and feel inviting, not discouraging.
```

### Add Command Palette
```
Create a powerful command palette (Cmd+K):
- Fuzzy search across sandboxes, agents, runs
- Quick actions: "Create Sandbox", "Deploy Agent", "View Logs"
- Recent items section
- Keyboard navigation with highlighted selection
- Action hints on the right (e.g., "Enter to select", "Tab to expand")
- Group results by type with subtle headers
- Animate in with scale + fade
```

### Mobile Responsive Polish
```
Make the interface work on tablet (768px+):
- Sidebar becomes a hamburger menu with slide-in drawer
- Stats row becomes 2x2 grid
- Data tables get horizontal scroll with sticky first column
- Cards stack in single column
- Modals become full-screen sheets from bottom
- Touch-friendly tap targets (minimum 44px)
```

---

## 🎨 DESIGN TOKENS REFERENCE

```css
/* Colors */
--primary: 238 84% 67%;        /* #4F46E5 Indigo */
--primary-foreground: 0 0% 100%;
--success: 160 84% 39%;         /* #10B981 Emerald */
--warning: 38 92% 50%;          /* #F59E0B Amber */
--destructive: 350 89% 60%;     /* #F43F5E Rose */

/* Dark Mode Backgrounds */
--background: 222 47% 11%;      /* #0F172A Slate-900 */
--card: 217 33% 17%;            /* #1E293B Slate-800 */
--muted: 215 25% 27%;           /* #334155 Slate-700 */

/* Light Mode Backgrounds */
--background: 0 0% 100%;        /* White */
--card: 210 40% 98%;            /* #F8FAFC Slate-50 */
--muted: 210 40% 96%;           /* #F1F5F9 Slate-100 */

/* Typography */
--font-sans: 'Inter', 'Geist', system-ui, sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', monospace;

/* Spacing Scale */
--space-1: 0.25rem;  /* 4px */
--space-2: 0.5rem;   /* 8px */
--space-3: 0.75rem;  /* 12px */
--space-4: 1rem;     /* 16px */
--space-6: 1.5rem;   /* 24px */
--space-8: 2rem;     /* 32px */

/* Border Radius */
--radius-sm: 0.375rem;  /* 6px */
--radius-md: 0.5rem;    /* 8px */
--radius-lg: 0.75rem;   /* 12px */
--radius-xl: 1rem;      /* 16px */
```

---

## 📦 RECOMMENDED LIBRARIES

Include these in the project:
- `@radix-ui/react-*` - Headless UI primitives
- `class-variance-authority` - Variant styling
- `clsx` + `tailwind-merge` - Class utilities
- `lucide-react` - Icons
- `recharts` - Charts
- `framer-motion` - Animations
- `@tanstack/react-table` - Data tables
- `date-fns` - Date formatting
- `sonner` - Toast notifications
- `cmdk` - Command palette
- `zustand` - State management
- `react-hot-toast` or `sonner` - Notifications

---

## 🗂️ SUGGESTED FILE STRUCTURE

```
app/
├── (dashboard)/
│   ├── layout.tsx          # Sidebar + top bar
│   ├── page.tsx             # Dashboard home
│   ├── sandboxes/
│   │   ├── page.tsx         # Sandbox list
│   │   └── [id]/page.tsx    # Sandbox detail
│   ├── agents/
│   │   ├── page.tsx         # Agent list
│   │   └── [id]/page.tsx    # Agent detail
│   ├── runs/
│   │   ├── page.tsx         # Runs table
│   │   └── [id]/page.tsx    # Run trace view
│   ├── templates/page.tsx   # Template gallery
│   ├── observability/page.tsx
│   └── settings/page.tsx
├── components/
│   ├── ui/                  # shadcn components
│   ├── dashboard/           # Dashboard-specific
│   ├── sandboxes/           # Sandbox components
│   ├── agents/              # Agent components
│   └── shared/              # Shared components
├── lib/
│   ├── api.ts               # API client
│   ├── utils.ts             # Utilities
│   └── constants.ts         # Constants
└── hooks/                   # Custom hooks
```

---

**This prompt is optimized for v0.dev to generate a production-quality frontend that matches the excellence of our backend architecture.**
