/**
 * BioNexus Frontend - Button Component
 * Styled button with variant support
 */

import { Component } from './Component';

export interface ButtonProps extends ComponentProps {
  variant?: 'primary' | 'secondary' | 'success' | 'warning' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  loading?: boolean;
  onClick?: () => void;
  children: string;
}

export class Button extends Component {
  private props: ButtonProps;

  constructor(props: ButtonProps) {
    super(props);
    this.props = {
      variant: 'primary',
      size: 'md',
      disabled: false,
      loading: false,
      ...props,
    };
  }

  render(): string {
    const { variant, size, disabled, loading, children } = this.props;

    const variantClasses = {
      primary: 'btn-primary',
      secondary: 'btn-secondary',
      success: 'btn-success',
      warning: 'btn-warning',
      danger: 'btn-danger',
      ghost: 'btn-ghost',
    };

    const sizeClasses = {
      sm: 'btn-sm',
      md: 'btn-md',
      lg: 'btn-lg',
    };

    return this.html`
      <button
        class="btn ${variantClasses[variant]} ${sizeClasses[size]} ${disabled ? 'disabled' : ''} ${loading ? 'loading' : ''}"
        ${disabled ? 'disabled' : ''}
        ${loading ? 'aria-busy="true"' : ''}
      >
        ${loading ? '<span class="loading-spinner"></span>' : ''}
        ${children}
      </button>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    this.element.addEventListener('click', (e) => {
      if (this.props.disabled || this.props.loading) {
        e.preventDefault();
        return;
      }
      this.props.onClick?.();
    });
  }
}
