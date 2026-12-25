/**
 * BioNexus Frontend - Dashboard Page
 * Home dashboard with quick stats, recent analyses, and quick actions
 */

import { Component } from '../components/Component';
import { appStore } from '../state/store';
import { apiService } from '../services/api-service';

export class DashboardPage extends Component {
  private unsubscribe: (() => void) | null = null;

  render(): string {
    const state = appStore.getState();

    return this.html`
      <div class="page dashboard-page">
        <header class="page-header mb-6">
          <h1 class="page-title">Dashboard</h1>
          <p class="page-subtitle">Overview of BioNexus platform activity</p>
        </header>

        <!-- Status Bar -->
        <div class="status-bar grid-4 gap-4 mb-6">
          <div class="stat-card card padded shadow-sm">
            <div class="stat-label">Analyses</div>
            <div class="stat-value">${state.analyses.size}</div>
          </div>
          <div class="stat-card card padded shadow-sm">
            <div class="stat-label">NEXUS Interpretations</div>
            <div class="stat-value">${state.nexusInterpretations.length}</div>
          </div>
          <div class="stat-card card padded shadow-sm">
            <div class="stat-label">Swarm Agents</div>
            <div class="stat-value">${state.swarmMembers.size}</div>
          </div>
          <div class="stat-card card padded shadow-sm">
            <div class="stat-label">System Status</div>
            <div class="stat-value status-${state.isConnected ? 'connected' : 'disconnected'}">
              ${state.isConnected ? 'Online' : 'Offline'}
            </div>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="quick-actions mb-6">
          <h3 class="section-title">Quick Actions</h3>
          <div class="action-grid grid-3 gap-4">
            <button class="action-card card padded shadow-sm" data-action="analyze">
              <div class="action-icon">🧬</div>
              <div class="action-title">Analyze Sequence</div>
              <div class="action-desc">Run GC content, ORF detection, translation</div>
            </button>
            <button class="action-card card padded shadow-sm" data-action="biokit">
              <div class="action-icon">🔧</div>
              <div class="action-title">BioKit Commands</div>
              <div class="action-desc">Access all 23 BioKit programs</div>
            </button>
            <button class="action-card card padded shadow-sm" data-action="nexus">
              <div class="action-icon">🧠</div>
              <div class="action-title">NEXUS Interpretation</div>
              <div class="action-desc">AI-powered biological insights</div>
            </button>
            <button class="action-card card padded shadow-sm" data-action="swarm">
              <div class="action-icon">🐝</div>
              <div class="action-title">Agent Swarm</div>
              <div class="action-desc">Multi-agent coordination</div>
            </button>
            <button class="action-card card padded shadow-sm" data-action="spannercg">
              <div class="action-icon">🕸️</div>
              <div class="action-title">Code Graph</div>
              <div class="action-desc">Explore dependencies & blast radius</div>
            </button>
            <button class="action-card card padded shadow-sm" data-action="report">
              <div class="action-icon">📄</div>
              <div class="action-title">Generate Report</div>
              <div class="action-desc">Create publication-quality reports</div>
            </button>
          </div>
        </div>

        <!-- Recent Analyses -->
        ${state.analyses.size > 0 ? this.html`
          <div class="recent-analyses">
            <h3 class="section-title">Recent Analyses</h3>
            <div class="table-container">
              <table class="results-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Type</th>
                    <th>Status</th>
                    <th>Progress</th>
                    <th>Created</th>
                  </tr>
                </thead>
                <tbody>
                  ${Array.from(state.analyses.values())
                    .slice(0, 5)
                    .map((a) => this.html`
                      <tr>
                        <td><code>${a.id.slice(0, 8)}...</code></td>
                        <td>${a.type}</td>
                        <td><span class="status-${a.status}">${a.status}</span></td>
                        <td>${a.progress}%</td>
                        <td>${new Date(a.createdAt).toLocaleString()}</td>
                      </tr>
                    `).join('')}
                </tbody>
              </table>
            </div>
          </div>
        ` : ''}
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    // Quick action buttons
    this.element.addEventListener('click', (e) => {
      const card = (e.target as HTMLElement).closest('.action-card') as HTMLElement;
      if (card) {
        const action = card.dataset.action;
        if (action === 'analyze') {
          (window as any).router?.navigate('analysis');
        } else if (action === 'biokit') {
          (window as any).router?.navigate('biokit');
        } else if (action === 'nexus') {
          (window as any).router?.navigate('nexus');
        } else if (action === 'swarm') {
          (window as any).router?.navigate('swarm');
        } else if (action === 'spannercg') {
          (window as any).router?.navigate('spannercg');
        } else if (action === 'report') {
          (window as any).router?.navigate('results');
        }
      }
    });

    // Subscribe to state changes
    this.unsubscribe = appStore.subscribe(() => {
      this.update({});
    });

    // Initial health check
    apiService.healthCheck().catch(() => {
      // Silent fail - connection status will be updated
    });
  }

  unmount(): void {
    if (this.unsubscribe) {
      this.unsubscribe();
    }
    super.unmount();
  }
}
