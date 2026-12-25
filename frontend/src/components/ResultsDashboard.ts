/**
 * BioNexus Frontend - Results Dashboard Component
 * Displays analysis results with metrics, visualizations, and ORFs
 */

import { Component } from './Component';
import type { AnalysisResults, ORFResult } from '../state/store';

export interface ResultsDashboardProps extends ComponentProps {
  analysisId: string;
  results: AnalysisResults | null;
  status: string;
  progress: number;
}

export class ResultsDashboard extends Component {
  private props: ResultsDashboardProps;

  constructor(props: ResultsDashboardProps) {
    super(props);
    this.props = {
      analysisId: '',
      results: null,
      status: 'idle',
      progress: 0,
      ...props,
    };
  }

  render(): string {
    const { status, progress, results } = this.props;

    if (status === 'idle') {
      return this.html`
        <div class="results-dashboard empty-state card padded shadow-md">
          <div class="empty-icon">🧬</div>
          <h3>No Analysis Results Yet</h3>
          <p class="text-secondary">Submit a sequence to see analysis results here.</p>
        </div>
      `;
    }

    if (status === 'failed') {
      return this.html`
        <div class="results-dashboard error-state card padded shadow-md">
          <div class="empty-icon">❌</div>
          <h3>Analysis Failed</h3>
          <p class="text-secondary">The analysis could not be completed. Please try again.</p>
        </div>
      `;
    }

    if (!results) {
      return this.html`
        <div class="results-dashboard loading-state card padded shadow-md">
          <div class="spinner"></div>
          <p class="text-secondary">Analyzing sequence...</p>
        </div>
      `;
    }

    return this.html`
      <div class="results-dashboard card padded shadow-md">
        <div class="results-header">
          <h3 class="results-title">Analysis Results</h3>
          <span class="status-badge status-complete">Complete</span>
        </div>

        <!-- Key Metrics -->
        <div class="metrics-grid grid-4 gap-4 mb-6">
          <div class="metric-card card padded shadow-sm">
            <div class="metric-label">Sequence Length</div>
            <div class="metric-value">${results.length}</div>
            <div class="metric-unit">bp</div>
          </div>
          <div class="metric-card card padded shadow-sm">
            <div class="metric-label">GC Content</div>
            <div class="metric-value">${results.gcPercentage?.toFixed(2) ?? 'N/A'}%</div>
            <div class="metric-unit">GC fraction</div>
          </div>
          <div class="metric-card card padded shadow-sm">
            <div class="metric-label">ORFs Found</div>
            <div class="metric-value">${results.orfs?.length ?? 0}</div>
            <div class="metric-unit">open reading frames</div>
          </div>
          <div class="metric-card card padded shadow-sm">
            <div class="metric-label">Translation</div>
            <div class="metric-value">${results.translation ? results.translation.length : 0}</div>
            <div class="metric-unit">amino acids</div>
          </div>
        </div>

        <!-- GC Content Gauge -->
        ${results.gcPercentage !== undefined ? this.renderGCGauge(results.gcPercentage) : ''}

        <!-- ORFs Table -->
        ${results.orfs && results.orfs.length > 0 ? this.renderORFs(results.orfs) : ''}

        <!-- Translation -->
        ${results.translation ? this.renderTranslation(results.translation) : ''}

        <!-- Predictions -->
        ${results.predictions ? this.renderPredictions(results.predictions) : ''}
      </div>
    `;
  }

  private renderGCGauge(gcPercentage: number): string {
    const gcColor = gcPercentage > 60 ? 'var(--color-success-500)' : gcPercentage > 40 ? 'var(--color-warning-500)' : 'var(--color-error-500)';

    return this.html`
      <div class="gc-gauge-section mb-6">
        <h4 class="section-title">GC Content</h4>
        <div class="gauge-container">
          <div class="gauge">
            <div class="gauge-fill" style="width: ${gcPercentage}%; background: ${gcColor}"></div>
          </div>
          <div class="gauge-value">${gcPercentage.toFixed(2)}%</div>
        </div>
        <p class="text-secondary text-sm">${gcPercentage > 60 ? 'High GC content - stable secondary structure likely' : gcPercentage > 40 ? 'Moderate GC content' : 'Low GC content - AT-rich region'}</p>
      </div>
    `;
  }

  private renderORFs(orfs: ORFResult[]): string {
    const rows = orfs.map((orf) => this.html`
      <tr>
        <td>${orf.start}</td>
        <td>${orf.end}</td>
        <td><span class="strand-badge strand-${orf.strand}">${orf.strand}</span></td>
        <td>${orf.frame}</td>
        <td>${orf.length}</td>
        <td><code class="seq-code">${orf.sequence}</code></td>
        ${orf.protein ? `<td><code class="protein-code">${orf.protein}</code></td>` : '<td>-</td>'}
      </tr>
    `).join('');

    return this.html`
      <div class="orfs-section mb-6">
        <h4 class="section-title">Open Reading Frames (${orfs.length})</h4>
        <div class="table-container">
          <table class="results-table">
            <thead>
              <tr>
                <th>Start</th>
                <th>End</th>
                <th>Strand</th>
                <th>Frame</th>
                <th>Length</th>
                <th>Sequence</th>
                <th>Protein</th>
              </tr>
            </thead>
            <tbody>
              ${rows}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  private renderTranslation(translation: string): string {
    return this.html`
      <div class="translation-section mb-6">
        <h4 class="section-title">Protein Translation</h4>
        <div class="sequence-viewer">
          <div class="sequence-content">
            <div class="sequence-line">
              <span class="sequence-bases">
                ${translation.split('').map((aa, i) => this.html`<span class="aa-base" title="${aa} at position ${i + 1}">${aa}</span>`).join('')}
              </span>
            </div>
          </div>
        </div>
        <p class="text-secondary text-sm">${translation.length} amino acids</p>
      </div>
    `;
  }

  private renderPredictions(predictions: any): string {
    const domains = predictions.domains || [];
    const transmembrane = predictions.transmembrane || [];

    return this.html`
      <div class="predictions-section">
        <h4 class="section-title">Structure Predictions</h4>
        <div class="predictions-grid grid-2 gap-4">
          ${domains.length > 0 ? this.html`
            <div class="card padded shadow-sm">
              <h5 class="subsection-title">Protein Domains (${domains.length})</h5>
              <ul class="domain-list">
                ${domains.map((d: any) => this.html`
                  <li class="domain-item">
                    <span class="domain-name">${d.name}</span>
                    <span class="domain-range">${d.start}-${d.end}</span>
                    <span class="domain-confidence">${(d.confidence * 100).toFixed(1)}%</span>
                  </li>
                `).join('')}
              </ul>
            </div>
          ` : ''}
          ${transmembrane.length > 0 ? this.html`
            <div class="card padded shadow-sm">
              <h5 class="subsection-title">Transmembrane Regions (${transmembrane.length})</h5>
              <ul class="tm-list">
                ${transmembrane.map((t: any) => this.html`
                  <li class="tm-item">
                    <span class="tm-type">${t.type}</span>
                    <span class="tm-range">${t.start}-${t.end}</span>
                    <span class="tm-confidence">${(t.confidence * 100).toFixed(1)}%</span>
                  </li>
                `).join('')}
              </ul>
            </div>
          ` : ''}
        </div>
      </div>
    `;
  }
}
