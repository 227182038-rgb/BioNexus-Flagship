/**
 * BioNexus Frontend - Base Component Class
 * Simple component lifecycle with render, mount, and update
 */

export interface ComponentProps {
  [key: string]: any;
}

export class Component {
  protected element: HTMLElement | null = null;
  protected props: ComponentProps;
  protected children: Map<string, Component> = new Map();

  constructor(props: ComponentProps = {}) {
    this.props = props;
  }

  protected html(strings: TemplateStringsArray, ...values: any[]): string {
    let result = '';
    strings.forEach((string, i) => {
      result += string;
      if (i < values.length) {
        result += values[i];
      }
    });
    return result;
  }

  protected render(): string {
    return '';
  }

  mount(container: string | HTMLElement): HTMLElement {
    const target = typeof container === 'string' ? document.querySelector(container) : container;
    if (!target) {
      throw new Error(`Container not found: ${container}`);
    }

    const template = document.createElement('template');
    template.innerHTML = this.render();
    this.element = template.content.firstElementChild as HTMLElement;

    target.appendChild(this.element);
    this.afterMount();
    return this.element;
  }

  protected afterMount(): void {
    // Override in subclasses
  }

  update(newProps: Partial<ComponentProps>): void {
    this.props = { ...this.props, ...newProps };
    if (this.element && this.element.parentElement) {
      const template = document.createElement('template');
      template.innerHTML = this.render();
      const newElement = template.content.firstElementChild as HTMLElement;
      this.element.parentElement.replaceChild(newElement, this.element);
      this.element = newElement;
      this.afterMount();
    }
  }

  unmount(): void {
    if (this.element && this.element.parentElement) {
      this.element.parentElement.removeChild(this.element);
      this.element = null;
    }
  }

  getElement(): HTMLElement | null {
    return this.element;
  }

  find(selector: string): HTMLElement | null {
    return this.element?.querySelector(selector) ?? null;
  }

  findAll(selector: string): NodeListOf<Element> {
    return this.element?.querySelectorAll(selector) ?? [];
  }

  on(event: string, selector: string | null, handler: EventListener): void {
    if (!this.element) return;

    if (selector) {
      // Event delegation
      this.element.addEventListener(event, (e) => {
        const target = e.target as HTMLElement;
        if (target.matches(selector)) {
          handler.call(this, e);
        }
      });
    } else {
      this.element.addEventListener(event, handler as EventListener);
    }
  }
}
