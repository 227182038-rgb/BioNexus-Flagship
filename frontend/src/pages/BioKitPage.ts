/**
 * BioNexus Frontend - BioKit Commands Page
 * Interface for all 23 BioKit programs
 */

import { Component } from '../components/Component';
import { BioKitCommands } from '../components/BioKitCommands';
import { appStore } from '../state/store';
import { apiService } from '../services/api-service';

export class BioKitPage extends Component {
  private bioKitCommands: BioKitCommands | null = null;

  render(): string {
    return this.html`
      <div class="page biokit-page">
        <header class="page-header mb-6">
          <h1 class="page-title">BioKit Commands</h1>
          <p class="page-subtitle">Access all 23 BioKit 2.0 deterministic programs</p>
        </header>

        <div id="biokit-commands-container"></div>
      </div>
    `;
  }

  protected afterMount(): void {
    const container = this.element?.querySelector('#biokit-commands-container');
    if (!container) return;

    this.bioKitCommands = new BioKitCommands({
      isRunning: false,
      onRun: async (command: string, inputs: Record<string, unknown>) => {
        try {
          appStore.addNotification('info', `Running ${command}...`);

          const result = await apiService.runBioKitProgram(command, inputs);

          appStore.addNotification('success', `${command} completed`);

          // Show result in a modal or alert
          const outputStr = JSON.stringify(result.outputs, null, 2);
          alert(`${command} Results:\n\n${outputStr.slice(0, 2000)}${outputStr.length > 2000 ? '...' : ''}`);
        } catch (error) {
          appStore.addNotification('error', `${command} failed: ${error}`);
        }
      },
    });

    this.bioKitCommands.mount(container);
  }

  unmount(): void {
    super.unmount();
  }
}
