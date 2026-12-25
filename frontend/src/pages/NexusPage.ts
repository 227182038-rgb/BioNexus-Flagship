/**
 * BioNexus Frontend - NEXUS Interpretation Page
 * AI-powered biological interpretation with multiple agents
 */

import { Component } from '../components/Component';
import { NexusInterpretation } from '../components/NexusInterpretation';
import { appStore } from '../state/store';

export class NexusPage extends Component {
  private nexusInterpretation: NexusInterpretation | null = null;

  render(): string {
    return this.html`
      <div class="page nexus-page">
        <header class="page-header mb-6">
          <h1 class="page-title">NEXUS Ω Interpretation</h3>
          <p class="page-subtitle">AI-native biological interpretation with multi-agent coordination</p>
        </header>

        <div id="nexus-container"></div>

        <!-- Recent Interpretations -->
        <div class="recent-interpretations mt-6">
          <h3 class="section-title">Recent Interpretations</h3>
          <div id="interpretations-list"></div>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    const container = this.element?.querySelector('#nexus-container');
    const listContainer = this.element?.querySelector('#interpretations-list');

    if (!container) return;

    this.nexusInterpretation = new NexusInterpretation({
      question: '',
      agent: 'literature',
      isSubmitting: false,
      interpretation: null,
      onSubmit: async (question: string, agent: string) => {
        try {
          const result = await window.apiService.interpret(question, agent);
          this.nexusInterpretation = new NexusInterpretation({
            question,
            agent,
            isSubmitting: false,
            interpretation: result,
            onSubmit: () => {},
          });
          container.innerHTML = '';
          this.nexusInterpretation.mount(container);
          this.renderInterpretationsList(listContainer);
        } catch (error) {
          appStore.addNotification('error', `Interpretation failed: ${error}`);
        }
      },
    });

    this.nexusInterpretation.mount(container);
    this.renderInterpretationsList(listContainer);

    // Subscribe to new interpretations
    appStore.subscribe(() => {
      this.renderInterpretationsList(listContainer);
    });
  }

  private renderInterpretationsList(container: HTMLElement | null): void {
    if (!container) return;

    const interpretations = appStore.getState().nexusInterpretations;
    container.innerHTML = interpretations.map((interp) => this.html`
      <div class="interpretation-item card padded shadow-sm mb-3">
        <div class="interpretation-header flex justify-between">
          <span class="interp-agent">${interp.agent}</span>
          <span class="interp-time">${new Date(interp.createdAt).toLocaleTimeString()}</span>
        </div>
        <div class="interp-question">${interp.question}</div>
        <div class="interp-answer">${interp.answer}</div>
        <div class="interp-confidence">Confidence: ${(interp.confidence * 100).toFixed(1)}%</div>
      </div>
    `).join('');
  }

  unmount(): void {
    super.unmount();
  }
}
