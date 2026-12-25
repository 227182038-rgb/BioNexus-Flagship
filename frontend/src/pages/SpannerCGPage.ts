/**
 * BioNexus Frontend - SpannerCG Code Graph Page
 * Code dependency visualization and blast radius analysis
 */

import { Component } from '../components/Component';
import { SpannerCGExplorer } from '../components/SpannerCGExplorer';
import { apiService } from '../services/api-service';
import { appStore } from '../state/store';

export class SpannerCGPage extends Component {
  private spannerCG: SpannerCGExplorer | null = null;

  render(): string {
    return this.html`
      <div class="page spannercg-page">
        <header class="page-header mb-6">
          <h1 class="page-title">Code Graph (SpannerCG)</h3>
          <p class="page-subtitle">Shared code graph: dependencies, call paths, blast radius</p>
        </header>

        <div id="spannercg-container"></div>
      </div>
    `;
  }

  protected afterMount(): void {
    const container = this.element?.querySelector('#spannercg-container');
    if (!container) return;

    this.spannerCG = new SpannerCGExplorer({
      isExploring: false,
      onExplore: async (query, repoId) => {
        try {
          this.spannerCG?.setExploring(true);
          appStore.addNotification('info', 'Querying code graph...');

          const result = await apiService.spannercgExplore(query, repoId);

          this.spannerCG?.showResults(result);
          this.spannerCG?.setExploring(false);
          appStore.addNotification('success', 'Graph query completed');
        } catch (error) {
          this.spannerCG?.setExploring(false);
          appStore.addNotification('error', `Graph query failed: ${error}`);
        }
      },
    });

    this.spannerCG.mount(container);

    // List repos
    apiService.spannercgListRepos().catch(() => {
      // Silent fail
    });
  }

  unmount(): void {
    super.unmount();
  }
}
