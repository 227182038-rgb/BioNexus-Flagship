/**
 * BioNexus Frontend - Card Component
 * Flexible card with header, body, footer sections
 */

import { Component } from './Component';

export interface CardProps extends ComponentProps {
  header?: string;
  footer?: string;
  padded?: boolean;
  bordered?: boolean;
  shadow?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  children: string;
}

export class Card extends Component {
  private props: CardProps;

  constructor(props: CardProps) {
    super(props);
    this.props = {
      padded: true,
      bordered: true,
      shadow: 'md',
      ...props,
    };
  }

  render(): string {
    const { header, footer, padded, bordered, shadow, children } = this.props;

    const shadowClasses = {
      xs: 'shadow-xs',
      sm: 'shadow-sm',
      md: 'shadow-md',
      lg: 'shadow-lg',
      xl: 'shadow-xl',
    };

    return this.html`
      <div class="card ${bordered ? 'bordered' : ''} ${shadowClasses[shadow]} ${padded ? 'padded' : ''}">
        ${header ? `<div class="card-header">${header}</div>` : ''}
        <div class="card-body">${children}</div>
        ${footer ? `<div class="card-footer">${footer}</div>` : ''}
      </div>
    `;
  }
}
