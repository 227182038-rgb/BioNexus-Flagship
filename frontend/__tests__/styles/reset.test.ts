import { describe, it, expect, beforeAll } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

describe('reset.css reset styles', () => {
  const resetPath = path.resolve(__dirname, '../../src/styles/reset.css');
  let resetContent: string;

  beforeAll(() => {
    resetContent = fs.readFileSync(resetPath, 'utf-8');
  });

  it('should exist', () => {
    expect(fs.existsSync(resetPath)).toBe(true);
  });

  it('should reset box-sizing', () => {
    expect(resetContent).toContain('box-sizing: border-box');
  });

  it('should reset margins and padding', () => {
    expect(resetContent).toContain('margin: 0');
    expect(resetContent).toContain('padding: 0');
  });

  it('should define font family reset', () => {
    expect(resetContent).toContain('--font-family-sans');
    expect(resetContent).toContain('--font-family-mono');
  });

  it('should define base typography styles', () => {
    expect(resetContent).toContain('font-size: var(--font-size-base)');
    expect(resetContent).toContain('line-height');
  });

  it('should reset form elements', () => {
    expect(resetContent).toContain('button, input, select, textarea');
    expect(resetContent).toContain('font: inherit');
  });

  it('should handle focus states for accessibility', () => {
    expect(resetContent).toContain(':focus-visible');
    expect(resetContent).toContain('outline: 2px');
  });

  it('should support reduced motion', () => {
    expect(resetContent).toContain('prefers-reduced-motion');
  });

  it('should handle selection styling', () => {
    expect(resetContent).toContain('::selection');
  });

  it('should reset list styles', () => {
    expect(resetContent).toContain('ul, ol');
    expect(resetContent).toContain('list-style');
  });

  it('should handle image/media display', () => {
    expect(resetContent).toContain('img, video, canvas, svg');
    expect(resetContent).toContain('display: block');
    expect(resetContent).toContain('max-width: 100%');
  });

  it('should handle scrollbar styling', () => {
    expect(resetContent).toContain('::-webkit-scrollbar');
    expect(resetContent).toContain('scrollbar-width');
  });

  it('should handle skip link for accessibility', () => {
    expect(resetContent).toContain('.skip-link');
  });
});