# BioNexus Frontend

Complete web application for the BioNexus platform — AI-powered bioinformatics with BioKit 2.0 and NEXUS Ω.

## Architecture

```
frontend/
├── index.html                    # Entry HTML with navigation
├── src/
│   ├── main.ts                   # App bootstrap, router initialization
│   ├── state/
│   │   └── store.ts              # Centralized state (pub/sub)
│   ├── services/
│   │   ├── api-client.ts         # Base API client
│   │   └── api-service.ts        # Enhanced API (all 23 BioKit + swarm + fan-out + SpannerCG)
│   ├── components/               # Reusable UI components
│   │   ├── Component.ts          # Base component class
│   │   ├── Button.ts             # Styled button with variants
│   │   ├── Card.ts               # Card layout component
│   │   ├── Modal.ts              # Accessible modal dialog
│   │   ├── ProgressIndicator.ts  # Progress bar with status
│   │   ├── SequenceViewer.ts     # Color-coded DNA/RNA/protein viewer
│   │   ├── NotificationToast.ts  # Toast notifications
│   │   ├── AnalysisForm.ts       # Sequence input form
│   │   ├── ResultsDashboard.ts   # Results display with metrics
│   │   ├── BioKitCommands.ts     # All 23 BioKit programs
│   │   ├── NexusInterpretation.ts # AI interpretation UI
│   │   ├── AgentSwarm.ts         # Swarm member visualization
│   │   ├── TeamworkSession.ts    # Multi-agent collaboration
│   │   ├── FanOutTasks.ts        # Task distribution UI
│   │   └── SpannerCGExplorer.ts  # Code graph explorer
│   ├── pages/                    # Route pages
│   │   ├── Router.ts             # Hash-based client router
│   │   ├── DashboardPage.ts      # Home dashboard
│   │   ├── AnalysisPage.ts       # Sequence analysis workflow
│   │   ├── BioKitPage.ts         # BioKit command interface
│   │   ├── NexusPage.ts          # AI interpretation
│   │   ├── SwarmPage.ts          # Agent swarm/teamwork/fan-out
│   │   ├── SpannerCGPage.ts      # Code graph exploration
│   │   └── ResultsPage.ts        # Results and reports
│   ├── styles/
│   │   ├── reset.css             # CSS reset
│   │   ├── theme.css             # Design system tokens
│   │   ├── utilities.css         # Utility classes
│   │   └── components.css        # Component-specific styles
│   └── types/
│       └── api.ts                # TypeScript interfaces
├── package.json
├── vite.config.ts
├── tsconfig.json
└── vitest.config.ts
```

## Features

### 1. Sequence Analysis (AnalysisPage)
- DNA/RNA/protein sequence input with IUPAC validation
- Real-time progress tracking
- GC content, ORF detection, translation
- Fan-out execution of multiple BioKit programs in parallel

### 2. BioKit Commands (BioKitPage)
- All 23 registered BioKit programs organized by category
- EXPERIMENTAL programs clearly marked
- Parameterized inputs for each command

### 3. NEXUS Interpretation (NexusPage)
- 5 agents: literature, validation, experiment, workflow, report
- Confidence scoring, citations, contradictions
- Recommended next steps

### 4. Agent Swarm (SwarmPage)
- **Swarm**: Register and monitor agent members (literature, validation, experiment, workflow, report)
- **Teamwork**: Create multi-agent collaboration sessions with shared context
- **Fan-Out**: Distribute tasks across multiple agents simultaneously and monitor execution

### 5. Code Graph (SpannerCGPage)
- Query shared code graph for dependencies, call paths, blast radius
- Example queries for common BioNexus code navigation

### 6. Dashboard & Results
- System status overview
- Recent analyses with status tracking
- Report generation (Markdown/HTML/PDF)

## Development

```bash
cd D:\BioNexus-Flagship\bionexus\frontend

# Install dependencies
npm install

# Start development server (port 3000)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run tests
npm test

# Type check
npm run typecheck

# Lint
npm run lint
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `npm` not recognized | Install Node.js LTS, restart terminal |
| PostCSS config error | Created `postcss.config.mjs` with empty `plugins: {}` |
| Vite cacheDir permission error | Added `cacheDir: '/tmp/vite-cache'` to `vite.config.ts` |
| Backend not available | Start FastAPI backend at `http://localhost:8000` |

See `bionexus-frontend-troubleshooting.md` in agent memory for full details.

## Backend Integration

The frontend proxies API requests to `http://localhost:8000` (FastAPI backend). Ensure the BioNexus backend is running:

```bash
# From the bionexus directory
pip install -e ".[dev]"
bionexus version
```

## ECC Integration

This frontend integrates with the ECC ecosystem:
- **Unified Memory**: Session context saved to `D:\BioNexus-Flagship\.ecc\memory\project\`
- **Continuous Learning v2**: Instincts stored in `D:\BioNexus-Flagship\.ecc\homunculus\projects\bionexus\`
- **SpannerCG**: Code graph at `D:\BioNexus-Flagship\.ecc\spannercg\`
- **ECC Rules**: Coding standards in `D:\BioNexus-Flagship\.agents\rules\`

## Browser Support

- Chrome/Edge (recommended)
- Firefox
- Safari

Requires JavaScript ES2020+ and Fetch API support.
