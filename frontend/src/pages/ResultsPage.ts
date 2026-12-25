/**
 * BioNexus Frontend - Results Page
 * Analysis results, reports, and scientific pipeline output
 */

import { Component } from '../components/Component';
import { ResultsDashboard } from '../components/ResultsDashboard';
import { appStore } from '../state/store';
import { apiService } from '../services/api-service';

export class ResultsPage extends Component {
  render(): string {
    const state = appStore.getState();

    return this.html`
      <div class="page results-page">
        <header class="page-header mb-6">
          <h1 class="page-title">Results & Reports</h3>
          <p class="page-subtitle">Analysis results, scientific pipeline output, and reports</p>
        </header>

        <!-- Report Generator -->
        <div class="report-generator card padded shadow-sm mb-6">
          <h3 class="section-title">Generate Report</h3>
          <div class="form-group mb-3">
            <label class="form-label">Report Title</label>
            <input type="text" id="report-title" class="form-input" placeholder="BioNexus Analysis Report" />
          </div>
          <div class="form-group mb-3">
            <label class="form-label">Questions to Include</label>
            <textarea id="report-questions" class="form-textarea" rows="3" placeholder="One question per line"></textarea>
          </div>
          <button id="generate-report-btn" class="btn btn-primary">Generate Report</button>
        </div>

        <!-- Analysis Results -->
        <div class="analysis-results">
          <h3 class="section-title">Recent Analysis Results</h3>
          <div id="results-list">
            ${state.analyses.size > 0
              ? Array.from(state.analyses.values()).map((a) => this.html`
                <div class="result-item card padded shadow-sm mb-3">
                  <div class="result-header flex justify-between">
                    <span class="result-id">${a.id.slice(0, 8)}...</span>
                    <span class="result-status status-${a.status}">${a.status}</span>
                  </div>
                  <div class="result-type">${a.type} sequence</div>
                  <div class="result-progress">
                    <div class="progress-track">
                      <div class="progress-bar" style="width: ${a.progress}%"></div>
                    </div>
                  </div>
                  ${a.results ? this.html`
                    <div class="result-summary">
                      <span>Length: ${a.results.length} bp</span>
                      <span>GC: ${a.results.gcPercentage?.toFixed(2) ?? 'N/A'}%</span>
                      <span>ORFs: ${a.results.orfs?.length ?? 0}</span>
                    </div>
                  ` : ''}
                </div>
              `).join('')
              : '<p class="text-secondary">No analysis results yet</p>'}
          </div>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const generateBtn = this.element.querySelector('#generate-report-btn') as HTMLButtonElement;
    const titleInput = this.element.querySelector('#report-title') as HTMLInputElement;
    const questionsInput = this.element.querySelector('#report-questions') as HTMLTextAreaElement;

    generateBtn.addEventListener('click', async () => {
      const title = titleInput.value.trim() || 'BioNexus Analysis Report';
      const questionsText = questionsInput.value.trim();
      const questions = questionsText ? questionsText.split('\n').filter((q) => q.trim()) : [];

      try {
        const result = await apiService.generateReport(title, questions);
        appStore.addNotification('success', `Report generated: ${result.n_sections} sections`);

        // Show report in alert or new view
        const reportWindow = window.open('', '_blank');
        if (reportWindow) {
          reportWindow.document.write(`
            <html><head><title>${result.title}</title></head>
            <body style="font-family: system-ui; padding: 2rem;">
              <h1>${result.title}</h1>
              ${result.markdown}
            </body></html>
          `);
          reportWindow.document.close();
        }
      } catch (error) {
        appStore.addNotification('error', `Report generation failed: ${error}`);
      }
    });
  }
}
