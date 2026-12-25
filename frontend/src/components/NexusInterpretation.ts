/**
 * BioNexus Frontend - NEXUS Interpretation Component
 * AI interpretation display with confidence, citations, contradictions
 */

import { Component } from './Component';

export interface NexusInterpretationProps extends ComponentProps {
  question: string;
  agent: string;
  onSubmit: (question: string, agent: string) => void;
  isSubmitting?: boolean;
  interpretation: any;
}

export class NexusInterpretation extends Component {
  private props: NexusInterpretationProps;

  constructor(props: NexusInterpretationProps) {
    super(props);
    this.props = {
      question: '',
      agent: 'literature',
      isSubmitting: false,
      interpretation: null,
      onSubmit: () => {},
      ...props,
    };
  }

  render(): string {
    const { question, agent, isSubmitting, interpretation } = this.props;

    const agents = ['literature', 'validation', 'experiment', 'workflow', 'report'];

    return this.html`
      <div class="nexus-interpretation card padded shadow-md">
        <div class="card-header">
          <h3 class="card-title">NEXUS Ω Interpretation</h3>
          <span class="nexus-badge">AI-Native</span>
        </div>
        <div class="card-body">
          <!-- Query Form -->
          <div class="interpretation-form mb-6">
            <div class="form-group mb-3">
              <label class="form-label" for="nexus-question">Ask NEXUS a Question</label>
              <textarea
                id="nexus-question"
                class="form-textarea"
                placeholder="e.g., What does this GC content suggest about the sequence?"
                rows="3"
                ${isSubmitting ? 'disabled' : ''}
              >${question}</textarea>
            </div>
            <div class="form-group mb-3">
              <label class="form-label" for="nexus-agent">Agent</label>
              <select id="nexus-agent" class="form-select" ${isSubmitting ? 'disabled' : ''}>
                ${agents.map((a) => this.html`<option value="${a}" ${agent === a ? 'selected' : ''}>${this.formatAgentName(a)}</option>`).join('')}
              </select>
            </div>
            <button
              id="nexus-submit"
              class="btn btn-primary"
              ${isSubmitting ? 'disabled' : ''}
            >
              ${isSubmitting ? '<span class="loading-spinner"></span> Interpreting...' : 'Interpret'}
            </button>
            <div id="nexus-error" class="form-error hidden"></div>
          </div>

          <!-- Interpretation Result -->
          ${interpretation ? this.renderInterpretation(interpretation) : ''}
        </div>
      </div>
    `;
  }

  private renderInterpretation(interp: any): string {
    const confidenceColor = interp.confidence > 0.7 ? 'var(--color-success-500)' : interp.confidence > 0.4 ? 'var(--color-warning-500)' : 'var(--color-error-500)';

    return this.html`
      <div class="interpretation-result mt-6">
        <div class="result-header flex justify-between items-start">
          <div>
            <h4 class="result-title">Interpretation</h4>
            <div class="agent-chip agent-${interp.agent}">${interp.agent}</div>
          </div>
          <div class="confidence-badge" style="color: ${confidenceColor}">
            Confidence: ${(interp.confidence * 100).toFixed(1)}%
          </div>
        </div>

        <div class="answer-box card padded shadow-sm mb-4">
          <div class="answer-label">Answer</div>
          <div class="answer-content">${interp.answer}</div>
        </div>

        ${interp.inference ? this.html`
          <div class="inference-box card padded shadow-sm mb-4">
            <div class="answer-label">Inference</div>
            <div class="answer-content">${interp.inference}</div>
          </div>
        ` : ''}

        ${interp.explanation ? this.html`
          <div class="explanation-box card padded shadow-sm mb-4">
            <div class="answer-label">Explanation</div>
            <div class="answer-content">${interp.explanation}</div>
          </div>
        ` : ''}

        <div class="result-meta grid-3 gap-4 mb-4">
          <div class="meta-item">
            <span class="meta-label">Evidence IDs</span>
            <span class="meta-value">${interp.evidence_ids?.length || 0}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">Contradictions</span>
            <span class="meta-value">${interp.contradictions?.length || 0}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">Citations</span>
            <span class="meta-value">${interp.citations?.length || 0}</span>
          </div>
        </div>

        ${interp.contradictions && interp.contradictions.length > 0 ? this.html`
          <div class="contradictions-box card padded shadow-sm mb-4" style="border-left: 4px solid var(--color-warning-500)">
            <div class="answer-label">⚠️ Contradictions / Caveats</div>
            <ul class="contradictions-list">
              ${interp.contradictions.map((c: string) => this.html`<li>${c}</li>`).join('')}
            </ul>
          </div>
        ` : ''}

        ${interp.recommended_next_step ? this.html`
          <div class="next-step-box card padded shadow-sm" style="border-left: 4px solid var(--color-primary-500)">
            <div class="answer-label">🔄 Recommended Next Step</div>
            <div class="answer-content">${interp.recommended_next_step}</div>
          </div>
        ` : ''}
      </div>
    `;
  }

  private formatAgentName(agent: string): string {
    const names: Record<string, string> = {
      literature: 'Literature Agent',
      validation: 'Validation Agent',
      experiment: 'Experiment Agent',
      workflow: 'Workflow Agent',
      report: 'Report Agent',
    };
    return names[agent] || agent;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const form = this.element;
    const textarea = form.querySelector('#nexus-question') as HTMLTextAreaElement;
    const select = form.querySelector('#nexus-agent') as HTMLSelectElement;
    const submitBtn = form.querySelector('#nexus-submit') as HTMLButtonElement;
    const errorEl = form.querySelector('#nexus-error') as HTMLDivElement;

    submitBtn.addEventListener('click', () => {
      const q = textarea.value.trim();
      const a = select.value as string;

      if (!q) {
        this.showError('Please enter a question');
        return;
      }

      errorEl.classList.add('hidden');
      this.props.onSubmit(q, a);
    });
  }

  private showError(message: string): void {
    const errorEl = this.element?.querySelector('#nexus-error') as HTMLDivElement;
    if (errorEl) {
      errorEl.textContent = message;
      errorEl.classList.remove('hidden');
    }
  }
}
