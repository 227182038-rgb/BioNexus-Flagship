/**
 * BioNexus Frontend - Analysis Form Component
 * Sequence input form with validation and submission
 */

import { Component } from './Component';

export interface AnalysisFormProps extends ComponentProps {
  onSubmit: (request: { sequence: string; type: 'dna' | 'rna' | 'protein' }) => void;
  isSubmitting?: boolean;
}

export class AnalysisForm extends Component {
  private props: AnalysisFormProps;

  constructor(props: AnalysisFormProps) {
    super(props);
    this.props = {
      isSubmitting: false,
      onSubmit: () => {},
      ...props,
    };
  }

  render(): string {
    return this.html`
      <div class="analysis-form card padded shadow-md">
        <div class="card-header">
          <h3 class="card-title">Sequence Analysis</h3>
        </div>
        <div class="card-body">
          <div class="form-group mb-4">
            <label class="form-label" for="sequence-input">DNA/RNA/Protein Sequence</label>
            <textarea
              id="sequence-input"
              class="form-textarea"
              placeholder="Enter sequence (e.g., ATGGCAGGTGACCCGTGA)"
              rows="6"
              ${this.props.isSubmitting ? 'disabled' : ''}
            ></textarea>
            <div class="form-hint">Supports IUPAC nucleotide and amino acid codes</div>
          </div>

          <div class="form-group mb-4">
            <label class="form-label" for="sequence-type">Sequence Type</label>
            <select id="sequence-type" class="form-select" ${this.props.isSubmitting ? 'disabled' : ''}>
              <option value="dna">DNA</option>
              <option value="rna">RNA</option>
              <option value="protein">Protein</option>
            </select>
          </div>

          <div class="form-actions flex gap-3">
            <button
              id="analyze-btn"
              class="btn btn-primary btn-lg"
              ${this.props.isSubmitting ? 'disabled' : ''}
            >
              ${this.props.isSubmitting ? '<span class="loading-spinner"></span> Analyzing...' : 'Analyze Sequence'}
            </button>
            <button
              id="clear-btn"
              class="btn btn-secondary btn-lg"
              ${this.props.isSubmitting ? 'disabled' : ''}
            >
              Clear
            </button>
          </div>

          <div id="form-error" class="form-error hidden"></div>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const form = this.element;
    const textarea = form.querySelector('#sequence-input') as HTMLTextAreaElement;
    const select = form.querySelector('#sequence-type') as HTMLSelectElement;
    const analyzeBtn = form.querySelector('#analyze-btn') as HTMLButtonElement;
    const clearBtn = form.querySelector('#clear-btn') as HTMLButtonElement;
    const errorEl = form.querySelector('#form-error') as HTMLDivElement;

    analyzeBtn.addEventListener('click', () => {
      const sequence = textarea.value.trim();
      const type = select.value as 'dna' | 'rna' | 'protein';

      if (!sequence) {
        this.showError('Please enter a sequence');
        return;
      }

      // Basic validation
      if (type === 'dna' && /[^ACGTNRYSWKMBDHV-]/i.test(sequence)) {
        this.showError('Invalid DNA sequence. Use IUPAC codes: A, C, G, T, N, R, Y, S, W, K, M, B, D, H, V, -');
        return;
      }

      if (type === 'rna' && /[^ACGUNRYSWKMBDHV-]/i.test(sequence)) {
        this.showError('Invalid RNA sequence. Use IUPAC codes: A, C, G, U, N, R, Y, S, W, K, M, B, D, H, V, -');
        return;
      }

      errorEl.classList.add('hidden');
      this.props.onSubmit({ sequence, type });
    });

    clearBtn.addEventListener('click', () => {
      textarea.value = '';
      errorEl.classList.add('hidden');
    });
  }

  private showError(message: string): void {
    const errorEl = this.element?.querySelector('#form-error') as HTMLDivElement;
    if (errorEl) {
      errorEl.textContent = message;
      errorEl.classList.remove('hidden');
    }
  }

  setSubmitting(submitting: boolean): void {
    this.props.isSubmitting = submitting;
    this.update({ isSubmitting: submitting });
  }
}
