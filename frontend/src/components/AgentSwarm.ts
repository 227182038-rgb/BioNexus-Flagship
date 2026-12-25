/**
 * BioNexus Frontend - Agent Swarm Component
 * Visualizes agent swarm members, their status, and coordination
 */

import { Component } from './Component';
import type { AgentSwarmMember } from '../state/store';

export interface AgentSwarmProps extends ComponentProps {
  members: AgentSwarmMember[];
  onRegister: (member: Partial<AgentSwarmMember>) => void;
  onUpdate: (id: string, updates: Partial<AgentSwarmMember>) => void;
}

export class AgentSwarm extends Component {
  private props: AgentSwarmProps;

  constructor(props: AgentSwarmProps) {
    super(props);
    this.props = {
      members: [],
      onRegister: () => {},
      onUpdate: () => {},
      ...props,
    };
  }

  render(): string {
    const { members } = this.props;

    const byStatus = members.reduce(
      (acc, m) => {
        acc[m.status] = (acc[m.status] || 0) + 1;
        return acc;
      },
      {} as Record<string, number>
    );

    return this.html`
      <div class="agent-swarm card padded shadow-md">
        <div class="card-header flex justify-between items-center">
          <h3 class="card-title">Agent Swarm</h3>
          <span class="swarm-count">${members.length} agents</span>
        </div>

        <!-- Swarm Status Overview -->
        <div class="swarm-overview grid-4 gap-4 mb-6">
          <div class="stat-card card padded shadow-sm">
            <div class="stat-value">${byStatus.active || 0}</div>
            <div class="stat-label">Active</div>
          </div>
          <div class="stat-card card padded shadow-sm">
            <div class="stat-value">${byStatus.idle || 0}</div>
            <div class="stat-label">Idle</div>
          </div>
          <div class="stat-card card padded shadow-sm">
            <div class="stat-value">${byStatus.completed || 0}</div>
            <div class="stat-label">Completed</div>
          </div>
          <div class="stat-card card padded shadow-sm">
            <div class="stat-value">${byStatus.error || 0}</div>
            <div class="stat-label">Error</div>
          </div>
        </div>

        <!-- Agent Members Grid -->
        <div class="swarm-members grid-3 gap-4">
          ${members.length > 0
            ? members.map((m) => this.renderAgentCard(m)).join('')
            : this.html`
              <div class="empty-swarm card padded shadow-sm text-center">
                <div class="empty-icon">🤖</div>
                <p>No agents registered yet</p>
              </div>
            `}
        </div>

        <!-- Register New Agent -->
        <div class="register-agent mt-6">
          <h4 class="section-title">Register Agent</h4>
          <div class="form-group mb-3">
            <label class="form-label">Agent Name</label>
            <input type="text" id="agent-name" class="form-input" placeholder="e.g., Literature Agent" />
          </div>
          <div class="form-group mb-3">
            <label class="form-label">Agent Type</label>
            <select id="agent-type" class="form-select">
              <option value="literature">Literature</option>
              <option value="validation">Validation</option>
              <option value="experiment">Experiment</option>
              <option value="workflow">Workflow</option>
              <option value="report">Report</option>
            </select>
          </div>
          <button id="register-agent-btn" class="btn btn-primary">Register Agent</button>
        </div>
      </div>
    `;
  }

  private renderAgentCard(member: AgentSwarmMember): string {
    const statusColors: Record<string, string> = {
      idle: 'var(--color-neutral-500)',
      active: 'var(--color-primary-500)',
      completed: 'var(--color-success-500)',
      error: 'var(--color-error-500)',
    };

    const statusIcons: Record<string, string> = {
      idle: '⏸️',
      active: '🔄',
      completed: '✅',
      error: '❌',
    };

    return this.html`
      <div class="agent-card card padded shadow-sm" data-id="${member.id}">
        <div class="agent-header flex justify-between items-start">
          <div>
            <span class="agent-name">${member.name}</span>
            <span class="agent-type">${member.type}</span>
          </div>
          <span class="agent-status" style="color: ${statusColors[member.status]}">
            ${statusIcons[member.status]} ${member.status}
          </span>
        </div>
        <div class="agent-body mt-3">
          <div class="agent-task">${member.currentTask || 'No current task'}</div>
          <div class="agent-metrics flex gap-4 mt-2 text-xs">
            <span>Tasks: ${member.tasksCompleted}</span>
            <span>Last: ${new Date(member.lastActive).toLocaleTimeString()}</span>
          </div>
        </div>
        <div class="agent-actions flex gap-2 mt-3">
          <button class="btn btn-secondary btn-sm activate-agent" data-id="${member.id}">
            ${member.status === 'active' ? 'Pause' : 'Activate'}
          </button>
          <button class="btn btn-secondary btn-sm complete-agent" data-id="${member.id}">
            Mark Complete
          </button>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const registerBtn = this.element.querySelector('#register-agent-btn') as HTMLButtonElement;
    const nameInput = this.element.querySelector('#agent-name') as HTMLInputElement;
    const typeSelect = this.element.querySelector('#agent-type') as HTMLSelectElement;

    registerBtn.addEventListener('click', () => {
      const name = nameInput.value.trim();
      const type = typeSelect.value as any;

      if (!name) return;

      this.props.onRegister({
        name,
        type,
        status: 'idle',
        currentTask: null,
        tasksCompleted: 0,
        lastActive: new Date().toISOString(),
      });

      nameInput.value = '';
    });

    // Agent action buttons
    this.element.addEventListener('click', (e) => {
      const target = e.target as HTMLElement;
      const activateBtn = target.closest('.activate-agent') as HTMLButtonElement;
      const completeBtn = target.closest('.complete-agent') as HTMLButtonElement;

      if (activateBtn) {
        const id = activateBtn.dataset.id;
        const member = this.props.members.find((m) => m.id === id);
        if (member) {
          this.props.onUpdate(id, {
            status: member.status === 'active' ? 'idle' : 'active',
          });
        }
      }

      if (completeBtn) {
        const id = completeBtn.dataset.id;
        this.props.onUpdate(id, {
          status: 'completed',
          tasksCompleted: this.props.members.find((m) => m.id === id)?.tasksCompleted ?? 0 + 1,
        });
      }
    });
  }
}
