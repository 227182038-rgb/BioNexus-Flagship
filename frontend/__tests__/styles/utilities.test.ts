import { describe, it, expect, beforeAll } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

describe('utilities.css utility classes', () => {
  const utilitiesPath = path.resolve(__dirname, '../../src/styles/utilities.css');
  let utilitiesContent: string;

  beforeAll(() => {
    utilitiesContent = fs.readFileSync(utilitiesPath, 'utf-8');
  });

  it('should exist', () => {
    expect(fs.existsSync(utilitiesPath)).toBe(true);
  });

  it('should define layout utility classes', () => {
    expect(utilitiesContent).toContain('.container');
    expect(utilitiesContent).toContain('.flex');
    expect(utilitiesContent).toContain('.flex-col');
    expect(utilitiesContent).toContain('.grid');
    expect(utilitiesContent).toContain('.grid-2');
    expect(utilitiesContent).toContain('.grid-3');
    expect(utilitiesContent).toContain('.grid-4');
  });

  it('should define spacing utility classes', () => {
    expect(utilitiesContent).toContain('.m-0');
    expect(utilitiesContent).toContain('.m-4');
    expect(utilitiesContent).toContain('.mt-4');
    expect(utilitiesContent).toContain('.p-4');
    expect(utilitiesContent).toContain('.px-3');
  });

  it('should define typography utility classes', () => {
    expect(utilitiesContent).toContain('.text-xs');
    expect(utilitiesContent).toContain('.text-base');
    expect(utilitiesContent).toContain('.text-lg');
    expect(utilitiesContent).toContain('.font-bold');
    expect(utilitiesContent).toContain('.font-mono');
    expect(utilitiesContent).toContain('.text-center');
  });

  it('should define badge components', () => {
    expect(utilitiesContent).toContain('.badge');
    expect(utilitiesContent).toContain('.badge-success');
    expect(utilitiesContent).toContain('.badge-warning');
    expect(utilitiesContent).toContain('.badge-danger');
    expect(utilitiesContent).toContain('.badge-info');
  });

  it('should define confidence indicator components', () => {
    expect(utilitiesContent).toContain('.confidence');
    expect(utilitiesContent).toContain('.confidence-bar');
    expect(utilitiesContent).toContain('.confidence-bar-fill');
    expect(utilitiesContent).toContain('.confidence-high');
    expect(utilitiesContent).toContain('.confidence-medium');
    expect(utilitiesContent).toContain('.confidence-low');
  });

  it('should define skeleton loading components', () => {
    expect(utilitiesContent).toContain('.skeleton');
    expect(utilitiesContent).toContain('@keyframes skeleton-shimmer');
  });

  it('should define nucleotide color classes', () => {
    expect(utilitiesContent).toContain('.nucleotide-a');
    expect(utilitiesContent).toContain('.nucleotide-c');
    expect(utilitiesContent).toContain('.nucleotide-g');
    expect(utilitiesContent).toContain('.nucleotide-t');
    expect(utilitiesContent).toContain('.nucleotide-u');
  });

  it('should define button components', () => {
    expect(utilitiesContent).toContain('.btn');
    expect(utilitiesContent).toContain('.btn-primary');
    expect(utilitiesContent).toContain('.btn-secondary');
    expect(utilitiesContent).toContain('.btn-danger');
    expect(utilitiesContent).toContain('.btn-sm');
    expect(utilitiesContent).toContain('.btn-lg');
  });

  it('should define card components', () => {
    expect(utilitiesContent).toContain('.card');
    expect(utilitiesContent).toContain('.card-body');
    expect(utilitiesContent).toContain('.card-header');
    expect(utilitiesContent).toContain('.card-footer');
  });

  it('should define data table components', () => {
    expect(utilitiesContent).toContain('.data-table');
    expect(utilitiesContent).toContain('.data-table th');
    expect(utilitiesContent).toContain('.data-table td');
  });

  it('should define accessibility helpers', () => {
    expect(utilitiesContent).toContain('.sr-only');
    expect(utilitiesContent).toContain('.hidden');
    expect(utilitiesContent).toContain('.skip-link');
  });
});