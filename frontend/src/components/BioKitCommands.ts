/**
 * BioNexus Frontend - BioKit Commands Component
 * Interface for all 23 BioKit programs organized by category
 */

import { Component } from './Component';

export interface BioKitCommandItem {
  name: string;
  label: string;
  category: string;
  description: string;
  experimental: boolean;
  inputs: Array<{ name: string; label: string; type: string; placeholder: string }>;
}

export interface BioKitCommandsProps extends ComponentProps {
  onRun: (command: string, inputs: Record<string, unknown>) => void;
  isRunning?: boolean;
}

const BIOKIT_COMMANDS: BioKitCommandItem[] = [
  // Sequence
  { name: 'gc_content', label: 'GC Content', category: 'sequence', description: 'Compute GC fraction and percentage', experimental: false, inputs: [{ name: 'sequence', label: 'Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }] },
  { name: 'transcribe', label: 'Transcribe DNA→RNA', category: 'sequence', description: 'Transcribe DNA to mRNA (T→U)', experimental: false, inputs: [{ name: 'sequence', label: 'DNA Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }] },
  { name: 'reverse_transcribe', label: 'Reverse Transcribe', category: 'sequence', description: 'Reverse-transcribe RNA to DNA (U→T)', experimental: false, inputs: [{ name: 'sequence', label: 'RNA Sequence', type: 'text', placeholder: 'AUGGCAGGU...' }] },
  { name: 'translate', label: 'Translate', category: 'sequence', description: 'Translate nucleotide to protein', experimental: false, inputs: [{ name: 'sequence', label: 'Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }, { name: 'frame', label: 'Frame', type: 'number', placeholder: '1' }] },
  { name: 'find_orfs', label: 'Find ORFs', category: 'orf', description: 'Find open reading frames in six frames', experimental: false, inputs: [{ name: 'sequence', label: 'Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }, { name: 'minimum_length', label: 'Min Length', type: 'number', placeholder: '30' }] },

  // Alignment
  { name: 'needleman_wunsch', label: 'Needleman-Wunsch', category: 'alignment', description: 'Global sequence alignment', experimental: false, inputs: [{ name: 'seq1', label: 'Sequence 1', type: 'text', placeholder: 'GATTACA' }, { name: 'seq2', label: 'Sequence 2', type: 'text', placeholder: 'GCATGCU' }] },
  { name: 'smith_waterman', label: 'Smith-Waterman', category: 'alignment', description: 'Local sequence alignment', experimental: false, inputs: [{ name: 'seq1', label: 'Sequence 1', type: 'text', placeholder: 'GATTACA' }, { name: 'seq2', label: 'Sequence 2', type: 'text', placeholder: 'GCATGCU' }] },
  { name: 'gotoh', label: 'Gotoh Alignment', category: 'alignment', description: 'Global alignment with affine gaps', experimental: false, inputs: [{ name: 'seq1', label: 'Sequence 1', type: 'text', placeholder: 'GATTACA' }, { name: 'seq2', label: 'Sequence 2', type: 'text', placeholder: 'GCATGCU' }] },

  // Assembly (Experimental)
  { name: 'debruijn_assemble', label: 'De Bruijn Assemble', category: 'assembly', description: 'Assemble reads using De Bruijn graph', experimental: true, inputs: [{ name: 'reads', label: 'Reads (JSON array)', type: 'text', placeholder: '["read1", "read2"]' }, { name: 'k', label: 'K-mer size', type: 'number', placeholder: '21' }] },

  // Primer
  { name: 'design_primer', label: 'Design Primer', category: 'primer', description: 'Design PCR primers', experimental: true, inputs: [{ name: 'template', label: 'Template', type: 'text', placeholder: 'ATGGCAGGT...' }] },
  { name: 'tm', label: 'Melting Temperature', category: 'primer', description: 'Compute primer Tm', experimental: false, inputs: [{ name: 'sequence', label: 'Primer Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }] },

  // CRISPR (Experimental)
  { name: 'design_guides', label: 'Design CRISPR Guides', category: 'crispr', description: 'Design sgRNA guides', experimental: true, inputs: [{ name: 'sequence', label: 'Target Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }] },
  { name: 'find_off_targets', label: 'Find Off-Targets', category: 'crispr', description: 'Find off-target sites', experimental: true, inputs: [{ name: 'guide', label: 'Guide (JSON)', type: 'text', placeholder: '{"spacer": "...", "pam": "NGG"}' }, { name: 'reference', label: 'Reference', type: 'text', placeholder: 'ATGGCAGGT...' }] },

  // BLAST
  { name: 'parse_blast_xml', label: 'Parse BLAST XML', category: 'blast', description: 'Parse BLAST XML results', experimental: false, inputs: [{ name: 'path', label: 'File Path', type: 'text', placeholder: '/path/to/blast.xml' }] },

  // I/O
  { name: 'parse_fasta', label: 'Parse FASTA', category: 'io', description: 'Parse FASTA file or text', experimental: false, inputs: [{ name: 'source', label: 'FASTA Source', type: 'text', placeholder: '/path/to/file.fasta or >header\nSEQ' }] },
  { name: 'parse_gff3', label: 'Parse GFF3', category: 'io', description: 'Parse GFF3 file or text', experimental: false, inputs: [{ name: 'source', label: 'GFF3 Source', type: 'text', placeholder: '/path/to/file.gff3' }] },
  { name: 'parse_bed', label: 'Parse BED', category: 'io', description: 'Parse BED file or text', experimental: false, inputs: [{ name: 'source', label: 'BED Source', type: 'text', placeholder: '/path/to/file.bed' }] },

  // PopGen
  { name: 'allele_stats', label: 'Allele Stats', category: 'popgen', description: 'Allele frequencies and heterozygosity', experimental: false, inputs: [{ name: 'genotypes', label: 'Genotypes (JSON)', type: 'text', placeholder: '[["A","A"],["A","a"]]' }] },
  { name: 'hardy_weinberg_test', label: 'Hardy-Weinberg', category: 'popgen', description: 'HWE chi-square test', experimental: false, inputs: [{ name: 'genotypes', label: 'Genotypes (JSON)', type: 'text', placeholder: '[["A","A"],["A","a"]]' }] },
  { name: 'fst', label: 'FST Calculation', category: 'popgen', description: 'Weir & Cockerham FST', experimental: false, inputs: [{ name: 'populations', label: 'Populations (JSON)', type: 'text', placeholder: '[[["A","A"]],[["a","a"]]]' }] },

  // Restriction
  { name: 'restriction_cut', label: 'Restriction Cut', category: 'restriction', description: 'Find enzyme cut sites', experimental: false, inputs: [{ name: 'enzyme_name', label: 'Enzyme', type: 'text', placeholder: 'EcoRI' }, { name: 'sequence', label: 'Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }] },

  // Statistics
  { name: 'sequence_complexity', label: 'Sequence Complexity', category: 'statistics', description: 'Shannon entropy', experimental: false, inputs: [{ name: 'sequence', label: 'Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }] },
  { name: 'kmer_count', label: 'K-mer Count', category: 'kmers', description: 'Count k-mers', experimental: false, inputs: [{ name: 'sequence', label: 'Sequence', type: 'text', placeholder: 'ATGGCAGGT...' }, { name: 'k', label: 'K', type: 'number', placeholder: '3' }] },
];

export class BioKitCommands extends Component {
  private props: BioKitCommandsProps;

  constructor(props: BioKitCommandsProps) {
    super(props);
    this.props = {
      isRunning: false,
      onRun: () => {},
      ...props,
    };
  }

  render(): string {
    const categories = [...new Set(BIOKIT_COMMANDS.map((c) => c.category))];

    return this.html`
      <div class="biokit-commands card padded shadow-md">
        <div class="card-header">
          <h3 class="card-title">BioKit 2.0 Commands</h3>
          <span class="command-count">${BIOKIT_COMMANDS.length} programs</span>
        </div>
        <div class="card-body">
          <div class="command-categories">
            ${categories.map((cat) => {
              const commands = BIOKIT_COMMANDS.filter((c) => c.category === cat);
              return this.html`
                <div class="command-category">
                  <h4 class="category-title">${this.formatCategory(cat)}</h4>
                  <div class="command-list">
                    ${commands.map((cmd) => this.renderCommand(cmd)).join('')}
                  </div>
                </div>
              `;
            }).join('')}
          </div>
        </div>
      </div>
    `;
  }

  private renderCommand(cmd: BioKitCommandItem): string {
    const experimentalBadge = cmd.experimental ? '<span class="exp-badge">EXPERIMENTAL</span>' : '';

    return this.html`
      <div class="command-item" data-command="${cmd.name}">
        <div class="command-header">
          <span class="command-name">${cmd.label}</span>
          ${experimentalBadge}
        </div>
        <div class="command-desc">${cmd.description}</div>
        <div class="command-inputs">
          ${cmd.inputs.map((input) => this.html`
            <div class="input-group">
              <label class="input-label">${input.label}</label>
              <input
                type="${input.type}"
                class="command-input"
                data-field="${input.name}"
                placeholder="${input.placeholder}"
              />
            </div>
          `).join('')}
        </div>
        <button class="btn btn-primary btn-sm run-command" data-command="${cmd.name}" ${this.props.isRunning ? 'disabled' : ''}>
          Run
        </button>
      </div>
    `;
  }

  private formatCategory(cat: string): string {
    return cat.charAt(0).toUpperCase() + cat.slice(1).replace(/_/g, ' ');
  }

  protected afterMount(): void {
    if (!this.element) return;

    this.element.addEventListener('click', (e) => {
      const target = e.target as HTMLElement;
      const btn = target.closest('.run-command') as HTMLButtonElement;
      if (!btn) return;

      const commandName = btn.dataset.command;
      if (!commandName) return;

      const itemEl = btn.closest('.command-item') as HTMLElement;
      const inputs: Record<string, unknown> = {};
      itemEl.querySelectorAll('.command-input').forEach((input) => {
        const field = input.dataset.field;
        const value = input.type === 'number' ? Number(input.value) : input.value;
        if (field) inputs[field] = value;
      });

      this.props.onRun(commandName, inputs);
    });
  }
}
