/**
 * BioNexus Frontend - SpannerCG Code Graph Explorer
 * Visualize code dependencies, call paths, and blast radius
 */

import { Component } from './Component';

export interface SpannerCGProps extends ComponentProps {
  onExplore: (query: string, repoId?: string) => void;
  isExploring?: boolean;
}

export class SpannerCGExplorer extends Component {
  private props: SpannerCGProps;

  constructor(props: SpannerCGProps) {
    super(props);
    this.props = {
      isExploring: false,
      onExplore: () => {},
      ...props,
    };
  }

  render(): string {
    const { isExploring } = this.props;

    return this.html`
      <div class="spannercg card padded shadow-md">
        <div class="card-header flex justify-between items-center">
          <h3 class="card-title">Code Graph (SpannerCG)</h3>
          <span class="graph-status">Shared Graph</span>
        </div>
        <div class="card-body">
          <div class="graph-intro mb-6">
            <p class="text-secondary">
              Query the shared code graph to understand dependencies, call paths,
              and blast radius across the BioNexus codebase.
            </p>
          </div>

          <!-- Exploration Form -->
          <div class="graph-form mb-6">
            <div class="form-group mb-3">
              <label class="form-label" for="graph-query">Query</label>
              <input
                type="text"
                id="graph-query"
                class="form-input"
                placeholder="e.g., How does gc_content connect to NEXUS?"
                ${isExploring ? 'disabled' : ''}
              />
            </div>
            <div class="form-group mb-3">
              <label class="form-label" for="graph-repo">Repository ID (optional)</label>
              <input
                type="text"
                id="graph-repo"
                class="form-input"
                placeholder="e.g., bionexus/bionexus-platform"
                ${isExploring ? 'disabled' : ''}
              />
            </div>
            <button
              id="graph-explore"
              class="btn btn-primary"
              ${isExploring ? 'disabled' : ''}
            >
              ${isExploring ? '<span class="loading-spinner"></span> Exploring...' : 'Explore Graph'}
            </button>
            <div id="graph-error" class="form-error hidden"></div>
          </div>

          <!-- Results -->
          <div id="graph-results" class="graph-results hidden">
            <div class="card padded shadow-sm">
              <h4 class="section-title">Graph Results</h4>
              <div id="graph-content" class="graph-content">
                <p class="text-secondary">Results will appear here...</p>
              </div>
            </div>
          </div>

          <!-- Example Queries -->
          <div class="example-queries mt-6">
            <h4 class="section-title">Example Queries</h4>
            <div class="query-chips">
              <button class="query-chip" data-query="How does the BioKit bridge layer connect to NEXUS?">
                Bridge → NEXUS
              </button>
              <button class="query-chip" data-query="What depends on gc_content in biokit_programs.py?">
                gc_content dependencies
              </button>
              <button class="query-chip" data-query="What is the blast radius of changing InProcessBioKit.run?">
                Blast radius analysis
              </button>
              <button class="query-chip" data-query="Trace call path from Nexus.interpret to Engine.register_claim">
                Call path trace
              </button>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const exploreBtn = this.element.querySelector('#graph-explore') as HTMLButtonElement;
    const queryInput = this.element.querySelector('#graph-query') as HTMLInputElement;
    const repoInput = this.element.querySelector('#graph-repo') as HTMLInputElement;
    const errorEl = this.element.querySelector('#graph-error') as HTMLDivElement;
    const resultsEl = this.element.querySelector('#graph-results') as HTMLElement;
    const contentEl = this.element.querySelector('#graph-content') as HTMLElement;

    exploreBtn.addEventListener('click', () => {
      const query = queryInput.value.trim();
      const repoId = repoInput.value.trim() || undefined;

      if (!query) {
        this.showError('Please enter a query');
        return;
      }

      errorEl.classList.add('hidden');
      this.props.onExplore(query, repoId);
    });

    // Example query chips
    this.element.addEventListener('click', (e) => {
      const chip = (e.target as HTMLElement).closest('.query-chip') as HTMLButtonElement;
      if (chip) {
        queryInput.value = chip.dataset.query || '';
      }
    });
  }

  showResults(data: any): void {
    const resultsEl = this.element?.querySelector('#graph-results') as HTMLElement;
    const contentEl = this.element?.querySelector('#graph-content') as HTMLElement;
    if (!resultsEl || !contentEl) return;

    resultsEl.classList.remove('hidden');
    contentEl.innerHTML = this.formatResults(data);
  }

  private formatResults(data: any): string {
    if (!data) return '<p class="text-secondary">No data returned</p>';

    if (typeof data === 'string') {
      return `<pre class="graph-json">${data}</pre>`;
    }

    if (Array.isArray(data)) {
      return this.html`
        <ul class="graph-list">
          ${data.map((item) => this.html`<li>${typeof item === 'object' ? JSON.stringify(item, null, 2) : item}</li>`).join('')}
        </ul>
      `;
    }

    return `<pre class="graph-json">${JSON.stringify(data, null, 2)}</pre>`;
  }

  private showError(message: string): void {
    const errorEl = this.element?.querySelector('#graph-error') as HTMLDivElement;
    if (errorEl) {
      errorEl.textContent = message;
      errorEl.classList.remove('hidden');
    }
  }

  setExploring(exploring: boolean): void {
    this.props.isExploring = exploring;
    this.update({ isExploring: exploring });
  }
}
