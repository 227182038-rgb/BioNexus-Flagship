/**
 * BioNexus Frontend - Progress Indicator Component
 * Progress bar with status text
 */

import { Component } from './Component';

export interface ProgressIndicatorProps extends ComponentProps {
  progress: number;
  status: string;
  showLabel?: boolean;
}

export class ProgressIndicator extends Component {
  private props: ProgressIndicatorProps;

  constructor(props: ProgressIndicatorProps) {
    super(props);
    this.props = {
      progress: 0,
      status: 'idle',
      showLabel: true,
      ...props,
    };
  }

  render(): string {
    const { progress, status, showLabel } = this.props;

    const statusColors = {
      idle: 'var(--color-neutral-300)',
      pending: 'var(--color-primary-500)',
      processing: 'var(--color-primary-500)',
      complete: 'var(--color-success-500)',
      failed: 'var(--color-error-500)',
    };

    return this.html`
      <div class="progress-container">
        ${showLabel ? `
          <div class="progress-header flex justify-between mb-2">
            <span class="progress-label">${status}</span>
            <span class="progress-value">${Math.round(progress)}%</span>
          </div>
        ` : ''}
        <div class="progress-track">
          <div
            class="progress-bar"
            style="width: ${progress}%; background-color: ${statusColors[status as keyof typeof statusColors]}"
          ></div>
        </div>
      </div>
    `;
  }
}
