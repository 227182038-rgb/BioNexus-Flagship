/**
 * BioNexus Frontend - Application State Store
 * Centralized state management with pub/sub pattern
 * Supports swarm, teamwork, and fan-out agent coordination
 */

export type AnalysisStatus = 'idle' | 'pending' | 'processing' | 'complete' | 'failed';

export interface SequenceAnalysis {
  id: string;
  sequence: string;
  type: 'dna' | 'rna' | 'protein';
  status: AnalysisStatus;
  progress: number;
  results: AnalysisResults | null;
  error: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface AnalysisResults {
  gcContent?: number;
  gcPercentage?: number;
  length: number;
  orfs: ORFResult[];
  translation?: string;
  molecularWeight?: number;
  isoelectricPoint?: number;
  predictions?: StructurePredictions;
}

export interface ORFResult {
  start: number;
  end: number;
  strand: 'forward' | 'reverse';
  frame: number;
  sequence: string;
  length: number;
  protein?: string;
}

export interface StructurePredictions {
  secondaryStructure?: {
    sequence: string;
    prediction: string;
    confidence: number[];
  };
  domains: Array<{
    start: number;
    end: number;
    name: string;
    description: string;
    confidence: number;
  }>;
  transmembrane: Array<{
    start: number;
    end: number;
    type: 'alpha' | 'beta';
    confidence: number;
  }>;
}

export interface BioKitCommand {
  name: string;
  status: 'idle' | 'running' | 'complete' | 'failed';
  result: any;
  error: string | null;
}

export interface NexusInterpretation {
  agent: string;
  question: string;
  answer: string;
  confidence: number;
  evidenceIds: string[];
  contradictions: string[];
  recommendedNextStep: string | null;
  createdAt: string;
}

export interface AgentSwarmMember {
  id: string;
  name: string;
  type: 'literature' | 'validation' | 'experiment' | 'workflow' | 'report';
  status: 'idle' | 'active' | 'completed' | 'error';
  currentTask: string | null;
  tasksCompleted: number;
  lastActive: string;
}

export interface TeamworkSession {
  id: string;
  name: string;
  description: string;
  status: 'forming' | 'active' | 'completed' | 'failed';
  members: AgentSwarmMember[];
  sharedContext: Record<string, unknown>;
  createdAt: string;
}

export interface FanOutTask {
  id: string;
  name: string;
  targetAgents: string[];
  status: 'pending' | 'distributed' | 'executing' | 'completed' | 'failed';
  results: Record<string, any>;
  createdAt: string;
}

export interface AppState {
  // Analysis
  analyses: Map<string, SequenceAnalysis>;
  activeAnalysisId: string | null;

  // BioKit
  biokitCommands: Map<string, BioKitCommand>;

  // NEXUS
  nexusInterpretations: NexusInterpretation[];

  // Agent Swarm
  swarmMembers: Map<string, AgentSwarmMember>;
  teamworkSessions: Map<string, TeamworkSession>;
  fanOutTasks: Map<string, FanOutTask>;

  // UI
  sidebarOpen: boolean;
  currentView: 'dashboard' | 'analysis' | 'results' | 'biokit' | 'nexus' | 'swarm' | 'spannercg';
  notifications: Array<{ id: string; type: 'info' | 'success' | 'warning' | 'error'; message: string; timestamp: string }>;

  // Connection
  isConnected: boolean;
  lastHealthCheck: string | null;
}

export type StateListener = (state: AppState) => void;

class AppStore {
  private state: AppState;
  private listeners: Set<StateListener> = new Set();

  constructor() {
    this.state = this.getInitialState();
  }

  private getInitialState(): AppState {
    return {
      analyses: new Map(),
      activeAnalysisId: null,
      biokitCommands: new Map(),
      nexusInterpretations: [],
      swarmMembers: new Map(),
      teamworkSessions: new Map(),
      fanOutTasks: new Map(),
      sidebarOpen: false,
      currentView: 'dashboard',
      notifications: [],
      isConnected: false,
      lastHealthCheck: null,
    };
  }

  getState(): AppState {
    return this.state;
  }

  subscribe(listener: StateListener): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  private notify(): void {
    this.listeners.forEach((listener) => listener(this.state));
  }

  // Analysis actions
  setAnalysis(id: string, analysis: Partial<SequenceAnalysis>): void {
    const existing = this.state.analyses.get(id);
    const updated: SequenceAnalysis = {
      id,
      sequence: '',
      type: 'dna',
      status: 'idle',
      progress: 0,
      results: null,
      error: null,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      ...existing,
      ...analysis,
      updatedAt: new Date().toISOString(),
    };
    this.state.analyses.set(id, updated);
    this.notify();
  }

  setActiveAnalysis(id: string | null): void {
    this.state.activeAnalysisId = id;
    this.notify();
  }

  updateAnalysisProgress(id: string, progress: number, status: AnalysisStatus): void {
    const analysis = this.state.analyses.get(id);
    if (analysis) {
      analysis.progress = progress;
      analysis.status = status;
      analysis.updatedAt = new Date().toISOString();
      this.state.analyses.set(id, analysis);
      this.notify();
    }
  }

  setAnalysisResults(id: string, results: AnalysisResults): void {
    const analysis = this.state.analyses.get(id);
    if (analysis) {
      analysis.results = results;
      analysis.status = 'complete';
      analysis.progress = 100;
      analysis.updatedAt = new Date().toISOString();
      this.state.analyses.set(id, analysis);
      this.notify();
    }
  }

  setAnalysisError(id: string, error: string): void {
    const analysis = this.state.analyses.get(id);
    if (analysis) {
      analysis.status = 'failed';
      analysis.error = error;
      analysis.updatedAt = new Date().toISOString();
      this.state.analyses.set(id, analysis);
      this.notify();
    }
  }

  // BioKit actions
  setBioKitCommand(id: string, command: Partial<BioKitCommand>): void {
    const existing = this.state.biokitCommands.get(id);
    const updated: BioKitCommand = {
      name: '',
      status: 'idle',
      result: null,
      error: null,
      ...existing,
      ...command,
    };
    this.state.biokitCommands.set(id, updated);
    this.notify();
  }

  // NEXUS actions
  addNexusInterpretation(interpretation: NexusInterpretation): void {
    this.state.nexusInterpretations.unshift(interpretation);
    this.notify();
  }

  // Agent Swarm actions
  setSwarmMember(id: string, member: Partial<AgentSwarmMember>): void {
    const existing = this.state.swarmMembers.get(id);
    const updated: AgentSwarmMember = {
      id,
      name: '',
      type: 'literature',
      status: 'idle',
      currentTask: null,
      tasksCompleted: 0,
      lastActive: new Date().toISOString(),
      ...existing,
      ...member,
      lastActive: new Date().toISOString(),
    };
    this.state.swarmMembers.set(id, updated);
    this.notify();
  }

  createTeamworkSession(session: Partial<TeamworkSession>): string {
    const id = `team_${Date.now()}`;
    const newSession: TeamworkSession = {
      id,
      name: '',
      description: '',
      status: 'forming',
      members: [],
      sharedContext: {},
      createdAt: new Date().toISOString(),
      ...session,
      id,
    };
    this.state.teamworkSessions.set(id, newSession);
    this.notify();
    return id;
  }

  updateTeamworkSession(id: string, updates: Partial<TeamworkSession>): void {
    const session = this.state.teamworkSessions.get(id);
    if (session) {
      Object.assign(session, updates);
      this.notify();
    }
  }

  createFanOutTask(task: Partial<FanOutTask>): string {
    const id = `fanout_${Date.now()}`;
    const newTask: FanOutTask = {
      id,
      name: '',
      targetAgents: [],
      status: 'pending',
      results: {},
      createdAt: new Date().toISOString(),
      ...task,
      id,
    };
    this.state.fanOutTasks.set(id, newTask);
    this.notify();
    return id;
  }

  updateFanOutTask(id: string, updates: Partial<FanOutTask>): void {
    const task = this.state.fanOutTasks.get(id);
    if (task) {
      Object.assign(task, updates);
      this.notify();
    }
  }

  // UI actions
  setSidebarOpen(open: boolean): void {
    this.state.sidebarOpen = open;
    this.notify();
  }

  setCurrentView(view: AppState['currentView']): void {
    this.state.currentView = view;
    this.notify();
  }

  addNotification(type: AppState['notifications'][0]['type'], message: string): string {
    const id = `notif_${Date.now()}`;
    const notification = {
      id,
      type,
      message,
      timestamp: new Date().toISOString(),
    };
    this.state.notifications.push(notification);
    // Auto-remove after 5 seconds
    setTimeout(() => {
      this.removeNotification(id);
    }, 5000);
    this.notify();
    return id;
  }

  removeNotification(id: string): void {
    this.state.notifications = this.state.notifications.filter((n) => n.id !== id);
    this.notify();
  }

  // Connection actions
  setConnectionStatus(connected: boolean): void {
    this.state.isConnected = connected;
    if (connected) {
      this.state.lastHealthCheck = new Date().toISOString();
    }
    this.notify();
  }
}

export const appStore = new AppStore();
