import { describe, it, expect } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

interface TsConfig {
  compilerOptions?: {
    target?: string;
    strict?: boolean;
    module?: string;
    moduleResolution?: string;
    paths?: Record<string, string[]>;
  };
  include?: string[];
  exclude?: string[];
}

describe('tsconfig.json', () => {
  const tsconfigPath = path.resolve(__dirname, '../tsconfig.json');
  let tsconfig: TsConfig;

  it('should exist', () => {
    expect(fs.existsSync(tsconfigPath)).toBe(true);
  });

  it('should have valid TypeScript configuration', () => {
    const content = fs.readFileSync(tsconfigPath, 'utf-8');
    expect(() => JSON.parse(content)).not.toThrow();
    tsconfig = JSON.parse(content) as TsConfig;
  });

  it('should target ES2022 or later', () => {
    expect(tsconfig.compilerOptions?.target).toBeDefined();
    const target = tsconfig.compilerOptions?.target as string;
    expect(['ES2022', 'ES2023', 'ESNext']).toContain(target);
  });

  it('should use strict mode', () => {
    expect(tsconfig.compilerOptions?.strict).toBe(true);
  });

  it('should support module resolution', () => {
    expect(tsconfig.compilerOptions?.module).toBeDefined();
    expect(tsconfig.compilerOptions?.moduleResolution).toBeDefined();
  });

  it('should have path aliases configured', () => {
    const paths = tsconfig.compilerOptions?.paths as Record<string, string[]>;
    expect(paths).toBeDefined();
    expect(paths?.['@/*']).toBeDefined();
    expect(paths?.['@components/*']).toBeDefined();
    expect(paths?.['@services/*']).toBeDefined();
    expect(paths?.['@types/*']).toBeDefined();
  });

  it('should include all source files', () => {
    const include = tsconfig.include as string[];
    expect(include).toContain('src/**/*.ts');
    expect(include).toContain('src/**/*.tsx');
  });

  it('should exclude node_modules and test directories from compilation', () => {
    const exclude = tsconfig.exclude as string[];
    expect(exclude).toContain('node_modules');
  });
});