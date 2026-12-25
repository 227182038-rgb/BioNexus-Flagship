/**
 * BioNexus Frontend - Modal Component
 * Accessible modal dialog with backdrop
 */

import { Component } from './Component';

export interface ModalProps extends ComponentProps {
  isOpen: boolean;
  title: string;
  onClose: () => void;
  children: string;
}

export class Modal extends Component {
  private props: ModalProps;

  constructor(props: ModalProps) {
    super(props);
    this.props = {
      isOpen: false,
      title: '',
      onClose: () => {},
      children: '',
      ...props,
    };
  }

  render(): string {
    if (!this.props.isOpen) {
      return '';
    }

    return this.html`
      <div class="modal-overlay" role="dialog" aria-modal="true" aria-label="${this.props.title}">
        <div class="modal-container">
          <div class="modal-header">
            <h2 class="modal-title">${this.props.title}</h2>
            <button class="modal-close" aria-label="Close">×</button>
          </div>
          <div class="modal-body">${this.props.children}</div>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const closeBtn = this.element.querySelector('.modal-close');
    const overlay = this.element.querySelector('.modal-overlay');

    closeBtn?.addEventListener('click', () => this.props.onClose());
    overlay?.addEventListener('click', (e) => {
      if (e.target === overlay) {
        this.props.onClose();
      }
    });

    // Escape key to close
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        this.props.onClose();
        document.removeEventListener('keydown', handleEscape);
      }
    };
    document.addEventListener('keydown', handleEscape);
  }

  open(): void {
    this.props.isOpen = true;
    this.update({ isOpen: true });
  }

  close(): void {
    this.props.isOpen = false;
    this.update({ isOpen: false });
  }
}
