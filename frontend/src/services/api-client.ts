/**
 * BioNexus Flagship - API Client
 * HTTP client for communicating with the FastAPI backend
 *
 * Called by: src/main.ts:10
 * Existing files: None (New API client service)
 * Data schemas: Matches FastAPI endpoints in nexus/api/app.py
 * User instruction: "make this project into an web app with optimized ui/ux and everything runs perffectly use eccc"
 */

const API_BASE_URL = process.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * API response envelope
 */
interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  metadata?: Record<string, unknown>;
}

/**
 * Health check response
 */
interface HealthResponse {
  status: string;
  version?: string;
  timestamp?: string;
}

/**
 * Analysis request
 */
interface AnalysisRequest {
  sequence: string;
  type: 'dna' | 'rna' | 'protein';
  includePredictions?: boolean;
}

/**
 * Analysis response
 */
interface AnalysisResponse {
  id: string;
  status: 'pending' | 'processing' | 'complete' | 'failed';
  results?: {
    gcContent?: number;
    orfs?: string[];
    translation?: string;
    predictions?: Record<string, unknown>;
  };
  createdAt: string;
}

/**
 * Error class for API errors
 */
class ApiError extends Error {
  status: number;
  response: Record<string, unknown>;

  constructor(status: number, message: string, response: Record<string, unknown>) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.response = response;
  }
}

/**
 * API client instance
 */
let baseUrl = API_BASE_URL;

/**
 * Initialize the API client
 */
function initializeAPIClient(baseURL: string): void {
  baseUrl = baseURL;
  console.log(`API client initialized with base URL: ${baseUrl}`);
}

/**
 * Generic fetch wrapper with error handling
 */
async function fetchAPI<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<ApiResponse<T>> {
  const url = `${baseUrl}${endpoint}`;

  const defaultHeaders: HeadersInit = {
    'Content-Type': 'application/json',
  };

  const response = await fetch(url, {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  });

  if (!response.ok) {
    let errorData: Record<string, unknown> = {};
    try {
      errorData = await response.json();
    } catch {
      errorData = { message: response.statusText };
    }
    throw new ApiError(response.status, response.statusText, errorData);
  }

  const data = (await response.json()) as T;
  return {
    success: true,
    data,
  };
}

/**
 * Health check endpoint
 */
async function healthCheck(): Promise<HealthResponse> {
  const response = await fetchAPI<HealthResponse>('/api/health');
  if (!response.success || !response.data) {
    throw new ApiError(500, 'Health check failed', {});
  }
  return response.data;
}

/**
 * Submit analysis job
 */
async function submitAnalysis(request: AnalysisRequest): Promise<AnalysisResponse> {
  const response = await fetchAPI<AnalysisResponse>('/api/analyze', {
    method: 'POST',
    body: JSON.stringify(request),
  });

  if (!response.success || !response.data) {
    throw new Error(response.error || 'Analysis submission failed');
  }
  return response.data;
}

/**
 * Get analysis status
 */
async function getAnalysisStatus(id: string): Promise<AnalysisResponse> {
  const response = await fetchAPI<AnalysisResponse>(`/api/analyze/${id}`);

  if (!response.success || !response.data) {
    throw new Error(response.error || 'Failed to get analysis status');
  }
  return response.data;
}

/**
 * Get results for completed analysis
 */
async function getAnalysisResults(id: string): Promise<AnalysisResponse> {
  const response = await fetchAPI<AnalysisResponse>(`/api/analyze/${id}/results`);

  if (!response.success || !response.data) {
    throw new Error(response.error || 'Failed to get analysis results');
  }
  return response.data;
}

/**
 * Validate sequence
 */
async function validateSequence(sequence: string, type: 'dna' | 'rna' | 'protein'): Promise<boolean> {
  const response = await fetchAPI<{ valid: boolean }>('/api/validate', {
    method: 'POST',
    body: JSON.stringify({ sequence, type }),
  });

  return response.success && response.data?.valid === true;
}

/**
 * Search sequences
 */
async function searchSequences(_query: string): Promise<AnalysisResponse[]> {
  const response = await fetchAPI<AnalysisResponse[]>('/api/search', {
    method: 'GET',
  });

  if (!response.success) {
    throw new Error(response.error || 'Search failed');
  }
  return response.data || [];
}

/**
 * API client exports
 */
export {
  API_BASE_URL,
  initializeAPIClient,
  healthCheck,
  submitAnalysis,
  getAnalysisStatus,
  getAnalysisResults,
  validateSequence,
  searchSequences,
  ApiError,
};

export type {
  ApiResponse,
  HealthResponse,
  AnalysisRequest,
  AnalysisResponse,
};