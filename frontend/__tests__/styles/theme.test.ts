import { describe, it, expect, beforeAll } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

describe('theme.css design tokens', () => {
  const themePath = path.resolve(__dirname, '../../../src/styles/theme.css');
  let themeContent: string;

  beforeAll(() => {
    themeContent = fs.readFileSync(themePath, 'utf-8');
  });

  it('should exist', () => {
    expect(fs.existsSync(themePath)).toBe(true);
  });

  it('should define primary color scale (50-900)', () => {
    for (let i = 50; i <= 900; i += 50) {
      if (i === 550) continue; // skip 550
      expect(themeContent).toContain(`--color-primary-${i}:`);
    }
  });

  it('should define secondary color scale (50-900)', () => {
    for (let i = 50; i <= 900; i += 50) {
      if (i === 550) continue;
      expect(themeContent).toContain(`--color-secondary-${i}:`);
    }
  });

  it('should define accent color scale (50-900)', () => {
    for (let i = 50; i <= 900; i += 50) {
      if (i === 550) continue;
      expect(themeContent).toContain(`--color-accent-${i}:`);
    }
  });

  it('should define semantic colors', () => {
    expect(themeContent).toContain('--color-success-500:');
    expect(themeContent).toContain('--color-warning-500:');
    expect(themeContent).toContain('--color-error-500:');
    expect(themeContent).toContain('--color-info-500:');
  });

  it('should define neutral color scale', () => {
    for (let i = 0; i <= 900; i += 100) {
      expect(themeContent).toContain(`--color-neutral-${i}:`);
    }
    expect(themeContent).toContain('--color-neutral-950:');
  });

  it('should define surface and background colors', () => {
    expect(themeContent).toContain('--color-bg-primary:');
    expect(themeContent).toContain('--color-bg-secondary:');
    expect(themeContent).toContain('--color-surface-primary:');
    expect(themeContent).toContain('--color-surface-border:');
  });

  it('should define text colors', () => {
    expect(themeContent).toContain('--color-text-primary:');
    expect(themeContent).toContain('--color-text-secondary:');
    expect(themeContent).toContain('--color-text-link:');
  });

  it('should define border colors', () => {
    expect(themeContent).toContain('--color-border-primary:');
    expect(themeContent).toContain('--color-border-focus:');
    expect(themeContent).toContain('--color-border-error:');
  });

  it('should define shadow scale', () => {
    expect(themeContent).toContain('--shadow-xs:');
    expect(themeContent).toContain('--shadow-sm:');
    expect(themeContent).toContain('--shadow-md:');
    expect(themeContent).toContain('--shadow-lg:');
    expect(themeContent).toContain('--shadow-xl:');
    expect(themeContent).toContain('--shadow-focus:');
  });

  it('should define border radius scale', () => {
    expect(themeContent).toContain('--radius-none:');
    expect(themeContent).toContain('--radius-sm:');
    expect(themeContent).toContain('--radius-md:');
    expect(themeContent).toContain('--radius-lg:');
    expect(themeContent).toContain('--radius-xl:');
    expect(themeContent).toContain('--radius-full:');
  });

  it('should define spacing scale (4px base)', () => {
    expect(themeContent).toContain('--space-0:');
    expect(themeContent).toContain('--space-1:');
    expect(themeContent).toContain('--space-2:');
    expect(themeContent).toContain('--space-3:');
    expect(themeContent).toContain('--space-4:');
    expect(themeContent).toContain('--space-6:');
    expect(themeContent).toContain('--space-8:');
  });

  it('should define typography tokens', () => {
    expect(themeContent).toContain('--font-family-sans:');
    expect(themeContent).toContain('--font-family-mono:');
    expect(themeContent).toContain('--font-size-xs:');
    expect(themeContent).toContain('--font-size-base:');
    expect(themeContent).toContain('--font-size-xl:');
    expect(themeContent).toContain('--font-weight-normal:');
    expect(themeContent).toContain('--font-weight-bold:');
    expect(themeContent).toContain('--line-height-normal:');
  });

  it('should define transition tokens', () => {
    expect(themeContent).toContain('--transition-fast:');
    expect(themeContent).toContain('--transition-normal:');
    expect(themeContent).toContain('--transition-slow:');
  });

  it('should define z-index scale', () => {
    expect(themeContent).toContain('--z-index-dropdown:');
    expect(themeContent).toContain('--z-index-modal:');
    expect(themeContent).toContain('--z-index-toast:');
  });

  it('should define container widths', () => {
    expect(themeContent).toContain('--container-sm:');
    expect(themeContent).toContain('--container-md:');
    expect(themeContent).toContain('--container-lg:');
    expect(themeContent).toContain('--container-xl:');
  });

  it('should define science-specific tokens', () => {
    expect(themeContent).toContain('--color-dna-a:');
    expect(themeContent).toContain('--color-dna-t:');
    expect(themeContent).toContain('--color-dna-g:');
    expect(themeContent).toContain('--color-dna-c:');
    expect(themeContent).toContain('--color-dna-u:');
    expect(themeContent).toContain('--color-confidence-high:');
    expect(themeContent).toContain('--color-confidence-medium:');
    expect(themeContent).toContain('--color-confidence-low:');
  });

  it('should support reduced motion media query', () => {
    expect(themeContent).toContain('prefers-reduced-motion: reduce');
  });
});