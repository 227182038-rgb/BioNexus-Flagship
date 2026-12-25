/**
 * BioNexus Flagship - Shared API Types
 * Type definitions matching FastAPI backend response models
 *
 * Called by: src/services/api-client.ts:6-8 (imports types)
 * Existing files: None (New shared types)
 * Data schemas: Matches FastAPI endpoints in nexus/api/app.py
 * User instruction: "make this project into an web app with optimized ui/ux and everything runs perffectly use eccc"
 */

// Base response envelope
export interface ApiResponse<T = unknown> {
  success: boolean;
  data?: T;
  error?: string;
  metadata?: Record<string, unknown>;
}

// Health check
export interface HealthResponse {
  status: string;
  version?: string;
  timestamp?: string;
  services?: {
    biokit?: boolean;
    nexus?: boolean;
    database?: boolean;
  };
}

// Analysis types
export type SequenceType = 'dna' | 'rna' | 'protein';

export interface AnalysisRequest {
  sequence: string;
  type: SequenceType;
  includePredictions?: boolean;
}

export interface AnalysisStatusResponse {
  id: string;
  status: 'pending' | 'processing' | 'complete' | 'failed';
  progress?: number;
  message?: string;
  createdAt: string;
  updatedAt: string;
}

export interface AnalysisResultsResponse {
  id: string;
  status: 'complete';
  sequence: string;
  type: SequenceType;
  results: {
    gcContent?: number;
    length: number;
    orfs?: OpenReadingFrame[];
    translation?: string;
    molecularWeight?: number;
    isoelectricPoint?: number;
    predictions?: StructurePredictions;
  };
  completedAt: string;
}

export interface OpenReadingFrame {
  start: number;
  end: number;
  strand: 'forward' | 'reverse';
  frame: number;
  sequence: string;
  length: number;
}

export interface StructurePredictions {
  secondaryStructure?: SecondaryStructurePrediction;
  domains?: DomainPrediction[];
  transmembrane?: TransmembranePrediction[];
}

export interface SecondaryStructurePrediction {
  sequence: string;
  prediction: string; // H=helix, E=sheet, C=coil
  confidence: number[];
}

export interface DomainPrediction {
  start: number;
  end: number;
  name: string;
  description: string;
  confidence: number;
}

export interface TransmembranePrediction {
  start: number;
  end: number;
  type: 'alpha' | 'beta';
  confidence: number;
}

// Validation
export interface ValidationResponse {
  valid: boolean;
  type: SequenceType;
  length: number;
  errors?: ValidationError[];
}

export interface ValidationError {
  position: number;
  character: string;
  expected: string[];
  message: string;
}

// Search
export interface SearchRequest {
  query: string;
  type?: SequenceType;
  limit?: number;
  offset?: number;
}

export interface SearchResult {
  id: string;
  sequence: string;
  type: SequenceType;
  description?: string;
  metadata?: Record<string, unknown>;
  score: number;
}

export interface SearchResponse {
  results: SearchResult[];
  total: number;
  limit: number;
  offset: number;
}

// BioKit commands
export interface BioKitRequest {
  command: 'gc' | 'orfs' | 'translate' | 'reverse-complement' | 'complement';
  sequence: string;
  options?: Record<string, unknown>;
}

export interface BioKitResponse {
  success: boolean;
  data?: BioKitData;
  error?: string;
}

export interface BioKitData {
  gcContent?: number;
  gcCount?: number;
  atCount?: number;
  orfs?: OpenReadingFrame[];
  translation?: string;
  reverseComplement?: string;
  complement?: string;
  sequence?: string;
}

// Report
export interface ReportRequest {
  analysisId: string;
  format: 'json' | 'html' | 'pdf';
  includeVisualizations?: boolean;
}

export interface ReportResponse {
  success: boolean;
  reportId?: string;
  downloadUrl?: string;
  error?: string;
}

// Error types
export interface ApiErrorResponse {
  success: false;
  error: string;
  code?: string;
  details?: Record<string, unknown>;
  timestamp: string;
  path: string;
}