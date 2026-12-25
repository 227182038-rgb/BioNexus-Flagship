/**
 * BioNexus Frontend - Analysis Page
 * Sequence analysis form with real-time results
 */

import { Component } from '../components/Component';
import { AnalysisForm } from '../components/AnalysisForm';
import { ProgressIndicator } from '../components/ProgressIndicator';
import { ResultsDashboard } from '../components/ResultsDashboard';
import { appStore } from '../state/store';
import { apiService } from '../services/api-service';

export class AnalysisPage extends Component {
  private analysisForm: AnalysisForm | null = null;
  private progressIndicator: ProgressIndicator | null = null;
  private resultsDashboard: ResultsDashboard | null = null;
  private currentAnalysisId: string | null = null;
  private pollInterval: any = null;

  render(): string {
    return this.html`
      <div class="page analysis-page">
        <header class="page-header mb-6">
          <h1 class="page-title">Sequence Analysis</h1>
          <p class="page-subtitle">Analyze DNA/RNA/protein sequences with BioKit 2.0</p>
        </header>

        <div class="analysis-layout grid-2 gap-6">
          <!-- Left: Form -->
          <div class="form-column">
            <div id="analysis-form-container"></div>
            <div id="progress-container"></div>
          </div>

          <!-- Right: Results -->
          <div class="results-column">
            <div id="results-container"></div>
          </div>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    // Mount sub-components
    const formContainer = this.element?.querySelector('#analysis-form-container');
    const progressContainer = this.element?.querySelector('#progress-container');
    const resultsContainer = this.element?.querySelector('#results-container');

    if (formContainer) {
      this.analysisForm = new AnalysisForm({
        onSubmit: (request) => this.handleAnalysisSubmit(request),
        isSubmitting: false,
      });
      this.analysisForm.mount(formContainer);
    }

    if (progressContainer) {
      this.progressIndicator = new ProgressIndicator({
        progress: 0,
        status: 'idle',
        showLabel: true,
      });
      this.progressIndicator.mount(progressContainer);
    }

    if (resultsContainer) {
      this.resultsDashboard = new ResultsDashboard({
        analysisId: '',
        results: null,
        status: 'idle',
        progress: 0,
      });
      this.resultsDashboard.mount(resultsContainer);
    }
  }

  private async handleAnalysisSubmit(request: { sequence: string; type: 'dna' | 'rna' | 'protein' }): Promise<void> {
    if (!this.analysisForm || !this.progressIndicator || !this.resultsDashboard) return;

    try {
      this.analysisForm.setSubmitting(true);
      this.progressIndicator = new ProgressIndicator({
        progress: 0,
        status: 'pending',
        showLabel: true,
      });
      // Re-mount progress
      const progressContainer = this.element?.querySelector('#progress-container');
      if (progressContainer) {
        progressContainer.innerHTML = '';
        this.progressIndicator.mount(progressContainer);
      }

      // Submit analysis
      const response = await apiService.interpret(
        `Analyze this ${request.type} sequence: ${request.sequence}`,
        'literature',
        { sequence: request.sequence, type: request.type }
      );

      // Create analysis record
      const analysisId = `analysis_${Date.now()}`;
      appStore.setAnalysis(analysisId, {
        sequence: request.sequence,
        type: request.type,
        status: 'processing',
        progress: 50,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      });
      appStore.setActiveAnalysis(analysisId);
      this.currentAnalysisId = analysisId;

      // Also run BioKit programs in parallel (fan-out)
      await this.runBioKitFanOut(request.sequence, request.type);

      // Update progress
      this.progressIndicator = new ProgressIndicator({
        progress: 100,
        status: 'complete',
        showLabel: true,
      });
      const progressContainer2 = this.element?.querySelector('#progress-container');
      if (progressContainer2) {
        progressContainer2.innerHTML = '';
        this.progressIndicator.mount(progressContainer2);
      }

      // Update results dashboard
      const results = {
        length: request.sequence.length,
        gcPercentage: request.type === 'dna' || request.type === 'rna'
          ? ((request.sequence.match(/[GCgc]/g) || []).length / request.sequence.length) * 100
          : undefined,
        orfs: [],
        translation: response.answer?.slice(0, 100) || '',
      };

      appStore.setAnalysisResults(analysisId, results);

      this.resultsDashboard = new ResultsDashboard({
        analysisId,
        results,
        status: 'complete',
        progress: 100,
      });
      const resultsContainer = this.element?.querySelector('#results-container');
      if (resultsContainer) {
        resultsContainer.innerHTML = '';
        this.resultsDashboard.mount(resultsContainer);
      }

      appStore.addNotification('success', 'Analysis completed successfully');

    } catch (error) {
      appStore.addNotification('error', `Analysis failed: ${error}`);
      if (this.currentAnalysisId) {
        appStore.setAnalysisError(this.currentAnalysisId, error instanceof Error ? error.message : String(error));
      }
    } finally {
      this.analysisForm?.setSubmitting(false);
    }
  }

  private async runBioKitFanOut(sequence: string, type: string): Promise<void> {
    // Fan-out: Run multiple BioKit programs in parallel
    const promises: Promise<any>[] = [];

    if (type === 'dna' || type === 'rna') {
      promises.push(apiService.gcContent(sequence));
      promises.push(apiService.sequenceComplexity(sequence));
    }

    if (type === 'dna') {
      promises.push(apiService.findOrfs(sequence, 6));
      promises.push(apiService.translate(sequence));
    }

    // Execute all in parallel (fan-out pattern)
    await Promise.allSettled(promises);
  }

  unmount(): void {
    if (this.pollInterval) {
      clearInterval(this.pollInterval);
    }
    super.unmount();
  }
}
