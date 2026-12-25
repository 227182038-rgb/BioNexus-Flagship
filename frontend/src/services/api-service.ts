/**
 * BioNexus Frontend - Enhanced API Service
 * Full coverage of FastAPI backend endpoints including:
 * - Health, Agents, Interpret, Validate, Index, Search
 * - BioKit programs (all 23)
 * - Report generation
 * - BioNexus scientific analysis pipeline
 * - Agent swarm, teamwork, fan-out coordination
 * - SpannerCG code graph integration
 */

import { appStore } from '../state/store';
import type {
  AnalysisRequest,
  HealthResponse,
  BioKitRequest,
  BioKitResponse,
  NexusInterpretation,
  AgentSwarmMember,
  TeamworkSession,
  FanOutTask,
} from '../state/store';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

class ApiService {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    const response = await fetch(url, {
      ...options,
      headers,
    });

    if (!response.ok) {
      let errorData: any = {};
      try {
        errorData = await response.json();
      } catch {
        errorData = { message: response.statusText };
      }
      throw new Error(errorData.error || errorData.message || response.statusText);
    }

    return response.json() as Promise<T>;
  }

  // ── Health ──
  async healthCheck(): Promise<HealthResponse> {
    const health = await this.request<HealthResponse>('/api/health');
    appStore.setConnectionStatus(true);
    return health;
  }

  // ── Agents ──
  async listAgents(): Promise<string[]> {
    return this.request<string[]>('/api/agents');
  }

  // ── Interpret ──
  async interpret(
    question: string,
    agent: string = 'literature',
    context: Record<string, unknown> = {}
  ): Promise<{
    answer: string;
    confidence: number;
    provider_model: string | null;
    citations: string[];
    contradictions: string[];
    recommended_next_step: string | null;
    evidence_ids: string[];
  }> {
    const result = await this.request<{
      answer: string;
      confidence: number;
      provider_model: string | null;
      citations: string[];
      contradictions: string[];
      recommended_next_step: string | null;
      evidence_ids: string[];
    }>('/api/interpret', {
      method: 'POST',
      body: JSON.stringify({ question, agent, context }),
    });

    // Store interpretation in app state
    const interpretation: NexusInterpretation = {
      agent,
      question,
      answer: result.answer,
      confidence: result.confidence,
      evidenceIds: result.evidence_ids,
      contradictions: result.contradictions,
      recommendedNextStep: result.recommended_next_step,
      createdAt: new Date().toISOString(),
    };
    appStore.addNexusInterpretation(interpretation);

    return result;
  }

  // ── Validate ──
  async validateClaim(claim: string, context: Record<string, unknown> = {}): Promise<{
    answer: string;
    confidence: number;
    citations: string[];
    contradictions: string[];
  }> {
    return this.request('/api/validate', {
      method: 'POST',
      body: JSON.stringify({ claim, context }),
    });
  }

  // ── Index ──
  async indexDocument(
    sourceUri: string,
    title: string,
    content: string,
    metadata: Record<string, unknown> = {}
  ): Promise<{ status: string; title: string; uri: string }> {
    return this.request('/api/index', {
      method: 'POST',
      body: JSON.stringify({ source_uri: sourceUri, title, content, metadata }),
    });
  }

  // ── Search ──
  async search(query: string, limit: number = 5): Promise<{ query: string; results: any[] }> {
    const url = `/api/search?q=${encodeURIComponent(query)}&limit=${limit}`;
    return this.request<{ query: string; results: any[] }>(url);
  }

  // ── BioKit ──
  async runBioKitProgram(
    program: string,
    inputs: Record<string, unknown>
  ): Promise<{
    program: string;
    outputs: Record<string, unknown>;
    fingerprint: string;
    experimental: boolean;
  }> {
    const result = await this.request<{
      program: string;
      outputs: Record<string, unknown>;
      fingerprint: string;
      experimental: boolean;
    }>('/api/biokit', {
      method: 'POST',
      body: JSON.stringify({ program, inputs }),
    });

    // Store command in app state
    appStore.setBioKitCommand(result.program, {
      name: result.program,
      status: 'complete',
      result: result.outputs,
      error: null,
    });

    return result;
  }

  // ── Report ──
  async generateReport(
    title: string,
    questions: string[]
  ): Promise<{ title: string; markdown: string; n_sections: number }> {
    return this.request('/api/report', {
      method: 'POST',
      body: JSON.stringify({ title, questions }),
    });
  }

  // ── BioNexus Scientific Analysis ──
  async analyzeScientific(query: string): Promise<any> {
    return this.request('/api/bionexus/analyze', {
      method: 'POST',
      body: JSON.stringify({ query }),
    });
  }

  async getAnalysisGraph(analysisId: string): Promise<any> {
    return this.request(`/api/bionexus/graph/${analysisId}`);
  }

  async getAnalysisEvidence(analysisId: string): Promise<any> {
    return this.request(`/api/bionexus/evidence/${analysisId}`);
  }

  async getAnalysisLiterature(analysisId: string): Promise<any> {
    return this.request(`/api/bionexus/literature/${analysisId}`);
  }

  async getAnalysisStructures(analysisId: string): Promise<any> {
    return this.request(`/api/bionexus/structures/${analysisId}`);
  }

  // ── All 23 BioKit Programs ──
  async gcContent(sequence: string) {
    return this.runBioKitProgram('gc_content', { sequence });
  }

  async transcribe(sequence: string) {
    return this.runBioKitProgram('transcribe', { sequence });
  }

  async reverseTranscribe(sequence: string) {
    return this.runBioKitProgram('reverse_transcribe', { sequence });
  }

  async translate(sequence: string, frame: number = 1, stopAtStop: boolean = true) {
    return this.runBioKitProgram('translate', { sequence, frame, stop_at_stop: stopAtStop });
  }

  async findOrfs(sequence: string, minimumLength: number = 30) {
    return this.runBioKitProgram('find_orfs', { sequence, minimum_length: minimumLength });
  }

  async needlemanWunsch(seq1: string, seq2: string, match = 1, mismatch = -1, gap = -2) {
    return this.runBioKitProgram('needleman_wunsch', { seq1, seq2, match, mismatch, gap });
  }

  async smithWaterman(seq1: string, seq2: string, match = 2, mismatch = -1, gap = -2) {
    return this.runBioKitProgram('smith_waterman', { seq1, seq2, match, mismatch, gap });
  }

  async gotoh(seq1: string, seq2: string, match = 1, mismatch = -1, gapOpen = -5, gapExtend = -1) {
    return this.runBioKitProgram('gotoh', { seq1, seq2, match, mismatch, gap_open: gapOpen, gap_extend: gapExtend });
  }

  async debruijnAssemble(reads: string[], k: number = 21) {
    return this.runBioKitProgram('debruijn_assemble', { reads, k });
  }

  async designPrimer(template: string, options: Record<string, unknown> = {}) {
    return this.runBioKitProgram('design_primer', { template, ...options });
  }

  async tm(sequence: string, method: string = 'nearest_neighbor', naConc: number = 50, primerConc: number = 250) {
    return this.runBioKitProgram('tm', { sequence, method, na_conc: naConc, primer_conc: primerConc });
  }

  async designGuides(sequence: string, guideLength: number = 20, pamPattern: string = 'NGG') {
    return this.runBioKitProgram('design_guides', { sequence, guide_length: guideLength, pam_pattern: pamPattern });
  }

  async findOffTargets(guide: any, reference: string, maxMismatches: number = 3) {
    return this.runBioKitProgram('find_off_targets', { guide, reference, max_mismatches: maxMismatches });
  }

  async parseBlastXml(path: string, maxEvalue?: number, minIdentity?: number) {
    return this.runBioKitProgram('parse_blast_xml', { path, max_evalue: maxEvalue, min_identity: minIdentity });
  }

  async parseFasta(source: string) {
    return this.runBioKitProgram('parse_fasta', { source });
  }

  async parseGff3(source: string) {
    return this.runBioKitProgram('parse_gff3', { source });
  }

  async parseBed(source: string) {
    return this.runBioKitProgram('parse_bed', { source });
  }

  async alleleStats(genotypes: any[][]) {
    return this.runBioKitProgram('allele_stats', { genotypes });
  }

  async hardyWeinbergTest(genotypes: any[][]) {
    return this.runBioKitProgram('hardy_weinberg_test', { genotypes });
  }

  async fst(populations: any[][][]) {
    return this.runBioKitProgram('fst', { populations });
  }

  async restrictionCut(enzymeName: string, sequence: string) {
    return this.runBioKitProgram('restriction_cut', { enzyme_name: enzymeName, sequence });
  }

  async sequenceComplexity(sequence: string) {
    return this.runBioKitProgram('sequence_complexity', { sequence });
  }

  async kmerCount(sequence: string, k: number) {
    return this.runBioKitProgram('kmer_count', { sequence, k });
  }

  // ── Agent Swarm / Teamwork / Fan-Out ──
  async registerSwarmMember(member: Partial<AgentSwarmMember>): Promise<{ id: string }> {
    return this.request('/api/swarm/register', {
      method: 'POST',
      body: JSON.stringify(member),
    });
  }

  async updateSwarmMember(id: string, updates: Partial<AgentSwarmMember>): Promise<void> {
    await this.request(`/api/swarm/members/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(updates),
    });
    appStore.setSwarmMember(id, updates);
  }

  async listSwarmMembers(): Promise<AgentSwarmMember[]> {
    const members = await this.request<AgentSwarmMember[]>('/api/swarm/members');
    members.forEach((m) => appStore.setSwarmMember(m.id, m));
    return members;
  }

  async createTeamworkSession(session: Partial<TeamworkSession>): Promise<{ id: string }> {
    const result = await this.request<{ id: string }>('/api/teamwork/sessions', {
      method: 'POST',
      body: JSON.stringify(session),
    });
    const sessionData = await this.getTeamworkSession(result.id);
    appStore.createTeamworkSession(sessionData);
    return result;
  }

  async getTeamworkSession(id: string): Promise<TeamworkSession> {
    return this.request(`/api/teamwork/sessions/${id}`);
  }

  async createFanOutTask(task: Partial<FanOutTask>): Promise<{ id: string }> {
    const result = await this.request<{ id: string }>('/api/fanout/tasks', {
      method: 'POST',
      body: JSON.stringify(task),
    });
    const taskData = await this.getFanOutTask(result.id);
    appStore.createFanOutTask(taskData);
    return result;
  }

  async getFanOutTask(id: string): Promise<FanOutTask> {
    return this.request(`/api/fanout/tasks/${id}`);
  }

  async executeFanOut(taskId: string): Promise<{ results: Record<string, any> }> {
    return this.request(`/api/fanout/tasks/${taskId}/execute`, {
      method: 'POST',
    });
  }

  // ── SpannerCG ──
  async spannercgExplore(query: string, repoId?: string): Promise<any> {
    return this.request('/api/spannercg/explore', {
      method: 'POST',
      body: JSON.stringify({ query, repo_id: repoId }),
    });
  }

  async spannercgListRepos(): Promise<any> {
    return this.request('/api/spannercg/repos');
  }
}

export const apiService = new ApiService();
