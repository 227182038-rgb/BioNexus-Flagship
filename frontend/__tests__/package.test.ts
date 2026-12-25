import { describe, it, expect } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

describe('package.json', () => {
  const packagePath = path.resolve(__dirname, '../../package.json');

  it('should exist', () => {
    expect(fs.existsSync(packagePath)).toBe(true);
  });

  it('should have required dependencies', () => {
    const pkg = JSON.parse(fs.readFileSync(packagePath, 'utf-8'));

    // Required dev dependencies
    expect(pkg.devDependencies).toBeDefined();
    expect(pkg.devDependencies.typescript).toBeDefined();
    expect(pkg.devDependencies.vite).toBeDefined();
    expect(pkg.devDependencies.vitest).toBeDefined();
    expect(pkg.devDependencies['@types/node']).toBeDefined();
    expect(pkg.devDependencies.eslint).toBeDefined();
    expect(pkg.devDependencies['@typescript-eslint/eslint-plugin']).toBeDefined();
    expect(pkg.devDependencies['@typescript-eslint/parser']).toBeDefined();
    expect(pkg.devDependencies.prettier).toBeDefined();
    expect(pkg.devDependencies.jsdom).toBeDefined();
    expect(pkg.devDependencies['@vitest/coverage-v8']).toBeDefined();
  });

  it('should have required scripts', () => {
    const pkg = JSON.parse(fs.readFileSync(packagePath, 'utf-8'));

    expect(pkg.scripts.dev).toBeDefined();
    expect(pkg.scripts.build).toBeDefined();
    expect(pkg.scripts.test).toBeDefined();
    expect(pkg.scripts.lint).toBeDefined();
    expect(pkg.scripts.typecheck).toBeDefined();
    expect(pkg.scripts.format).toBeDefined();
  });

  it('should have module type', () => {
    const pkg = JSON.parse(fs.readFileSync(packagePath, 'utf-8'));
    expect(pkg.type).toBe('module');
  });

  it('should have node engine requirement', () => {
    const pkg = JSON.parse(fs.readFileSync(packagePath, 'utf-8'));
    expect(pkg.engines.node).toBeDefined();
  });
});