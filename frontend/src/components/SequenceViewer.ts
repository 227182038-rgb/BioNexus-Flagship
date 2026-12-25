/**
 * BioNexus Frontend - Sequence Viewer Component
 * Color-coded DNA/RNA/protein sequence visualization with base pairing
 */

import { Component } from './Component';

export interface SequenceViewerProps extends ComponentProps {
  sequence: string;
  type: 'dna' | 'rna' | 'protein';
  showLineNumbers?: boolean;
  lineLength?: number;
  highlights?: Array<{ start: number; end: number; label: string; color: string }>;
}

const BASE_COLORS: Record<string, string> = {
  A: 'var(--color-dna-a)',
  T: 'var(--color-dna-t)',
  G: 'var(--color-dna-g)',
  C: 'var(--color-dna-c)',
  U: 'var(--color-dna-u)',
  R: 'var(--color-primary-500)',
  Y: 'var(--color-secondary-500)',
  S: 'var(--color-accent-500)',
  W: 'var(--color-warning-500)',
  K: 'var(--color-error-500)',
  M: 'var(--color-success-500)',
  B: 'var(--color-info-500)',
  D: 'var(--color-danger-500)',
  H: 'var(--color-primary-600)',
  V: 'var(--color-secondary-600)',
  N: 'var(--color-neutral-500)',
  '-': 'var(--color-neutral-300)',
};

export class SequenceViewer extends Component {
  private props: SequenceViewerProps;

  constructor(props: SequenceViewerProps) {
    super(props);
    this.props = {
      sequence: '',
      type: 'dna',
      showLineNumbers: true,
      lineLength: 60,
      highlights: [],
      ...props,
    };
  }

  render(): string {
    const { sequence, type, showLineNumbers, lineLength, highlights } = this.props;

    if (!sequence) {
      return this.html`
        <div class="sequence-viewer empty">
          <p class="text-secondary">No sequence data</p>
        </div>
      `;
    }

    const lines: string[] = [];
    for (let i = 0; i < sequence.length; i += lineLength) {
      const lineSeq = sequence.slice(i, i + lineLength);
      const lineNum = Math.floor(i / lineLength) + 1;
      lines.push(this.renderLine(lineSeq, lineNum, showLineNumbers, lineLength, highlights));
    }

    return this.html`
      <div class="sequence-viewer">
        <div class="sequence-header">
          <span class="sequence-type-badge">${type.toUpperCase()}</span>
          <span class="sequence-length">Length: ${sequence.length} bp</span>
        </div>
        <div class="sequence-content">
          ${lines.join('')}
        </div>
      </div>
    `;
  }

  private renderLine(
    seq: string,
    lineNum: number,
    showLineNumbers: boolean,
    lineLength: number,
    highlights: Array<{ start: number; end: number; label: string; color: string }>
  ): string {
    const bases = seq.split('').map((base, index) => {
      const globalIndex = (lineNum - 1) * lineLength + index;
      const color = BASE_COLORS[base.toUpperCase()] || 'var(--color-neutral-600)';
      const highlight = highlights.find((h) => globalIndex >= h.start && globalIndex <= h.end);
      const highlightStyle = highlight
        ? `background-color: ${highlight.color}; color: var(--color-neutral-0);`
        : `color: ${color};`;

      return this.html`
        <span class="base" style="${highlightStyle}" title="${base} at position ${globalIndex + 1}">
          ${base}
        </span>
      `;
    }).join('');

    return this.html`
      <div class="sequence-line">
        ${showLineNumbers ? `<span class="line-number">${lineNum}</span>` : ''}
        <span class="sequence-bases">${bases}</span>
      </div>
    `;
  }
}
