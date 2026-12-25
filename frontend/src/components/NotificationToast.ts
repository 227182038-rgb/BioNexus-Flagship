/**
 * BioNexus Frontend - Notification Toast Component
 * Toast notifications for success, error, warning, info
 */

import { Component } from './Component';

export interface NotificationToastProps extends ComponentProps {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  message: string;
  onDismiss: () => void;
}

export class NotificationToast extends Component {
  private props: NotificationToastProps;

  constructor(props: NotificationToastProps) {
    super(props);
    this.props = {
      id: '',
      type: 'info',
      message: '',
      onDismiss: () => {},
      ...props,
    };
  }

  render(): string {
    const { type, message } = this.props;

    const typeIcons = {
      info: 'ℹ️',
      success: '✅',
      warning: '⚠️',
      error: '❌',
    };

    const typeColors = {
      info: 'var(--color-info-500)',
      success: 'var(--color-success-500)',
      warning: 'var(--color-warning-500)',
      error: 'var(--color-error-500)',
    };

    return this.html`
      <div class="toast toast-${type}" role="alert" aria-live="polite">
        <div class="toast-icon">${typeIcons[type]}</div>
        <div class="toast-message">${message}</div>
        <button class="toast-dismiss" aria-label="Dismiss">×</button>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const dismissBtn = this.element.querySelector('.toast-dismiss');
    dismissBtn?.addEventListener('click', () => {
      this.props.onDismiss();
      this.unmount();
    });

    // Auto-dismiss after 5 seconds
    setTimeout(() => {
      this.props.onDismiss();
      this.unmount();
    }, 5000);
  }
}
