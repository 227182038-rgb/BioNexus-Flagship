/**
 * BioNexus Frontend - Fan-Out Tasks Component
 * Distribute tasks across multiple agents and monitor execution
 */

import { Component } from './Component';
import type { FanOutTask } from '../state/store';

export interface FanOutProps extends ComponentProps {
  tasks: FanOutTask[];
  onCreate: (task: Partial<FanOutTask>) => void;
  onExecute: (taskId: string) => void;
}

export class FanOutTasks extends Component {
  private props: FanOutProps;

  constructor(props: FanOutProps) {
    super(props);
    this.props = {
      tasks: [],
      onCreate: () => {},
      onExecute: () => {},
      ...props,
    };
  }

  render(): string {
    const { tasks } = this.props;

    return this.html`
      <div class="fanout card padded shadow-md">
        <div class="card-header flex justify-between items-center">
          <h3 class="card-title">Fan-Out Task Distribution</h3>
          <span class="task-count">${tasks.length} tasks</span>
        </div>

        <div class="fanout-body">
          <!-- Task List -->
          <div class="tasks-list">
            ${tasks.length > 0
              ? tasks.map((t) => this.renderTaskCard(t)).join('')
              : this.html`
                <div class="empty-tasks card padded shadow-sm text-center">
                  <div class="empty-icon">📤</div>
                  <p>No fan-out tasks yet</p>
                </div>
              `}
          </div>

          <!-- Create Fan-Out Task -->
          <div class="create-task mt-6 card padded shadow-sm">
            <h4 class="section-title">Distribute Task to Agents</h4>
            <div class="form-group mb-3">
              <label class="form-label">Task Name</label>
              <input type="text" id="task-name" class="form-input" placeholder="e.g., Analyze all BRCA1 variants" />
            </div>
            <div class="form-group mb-3">
              <label class="form-label">Target Agents</label>
              <div class="agent-checkboxes">
                <label class="checkbox-label">
                  <input type="checkbox" value="literature" checked /> Literature
                </label>
                <label class="checkbox-label">
                  <input type="checkbox" value="validation" checked /> Validation
                </label>
                <label class="checkbox-label">
                  <input type="checkbox" value="experiment" /> Experiment
                </label>
                <label class="checkbox-label">
                  <input type="checkbox" value="workflow" /> Workflow
                </label>
                <label class="checkbox-label">
                  <input type="checkbox" value="report" /> Report
                </label>
              </div>
            </div>
            <button id="create-fanout-btn" class="btn btn-primary">Distribute Task</button>
          </div>
        </div>
      </div>
    `;
  }

  private renderTaskCard(task: FanOutTask): string {
    const statusColors: Record<string, string> = {
      pending: 'var(--color-neutral-500)',
      distributed: 'var(--color-primary-500)',
      executing: 'var(--color-primary-500)',
      completed: 'var(--color-success-500)',
      failed: 'var(--color-error-500)',
    };

    return this.html`
      <div class="task-card card padded shadow-sm" data-id="${task.id}">
        <div class="task-header flex justify-between items-start">
          <div>
            <span class="task-name">${task.name}</span>
            <span class="task-status" style="color: ${statusColors[task.status]}">
              ● ${task.status}
            </span>
          </div>
          <span class="target-count">${task.targetAgents.length} agents</span>
        </div>
        <div class="task-body mt-3">
          <div class="task-results">
            ${Object.entries(task.results).length > 0
              ? Object.entries(task.results).map(([agent, result]) => this.html`
                <div class="agent-result">
                  <span class="agent-name">${agent}</span>
                  <span class="agent-result-value">${typeof result === 'object' ? JSON.stringify(result).slice(0, 50) : result}</span>
                </div>
              `).join('')
              : '<span class="text-secondary">No results yet</span>'}
          </div>
        </div>
        <div class="task-actions flex gap-2 mt-3">
          ${task.status === 'pending' || task.status === 'failed' ? this.html`
            <button class="btn btn-primary btn-sm execute-task" data-id="${task.id}">Execute</button>
          ` : ''}
          <button class="btn btn-secondary btn-sm view-task" data-id="${task.id}">View Details</button>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const createBtn = this.element.querySelector('#create-fanout-btn') as HTMLButtonElement;
    const nameInput = this.element.querySelector('#task-name') as HTMLInputElement;

    createBtn.addEventListener('click', () => {
      const name = nameInput.value.trim();
      if (!name) return;

      const selectedAgents = Array.from(
        this.element.querySelectorAll('.agent-checkboxes input:checked')
      ).map((cb) => (cb as HTMLInputElement).value);

      this.props.onCreate({
        name,
        targetAgents: selectedAgents,
        status: 'pending',
        results: {},
        createdAt: new Date().toISOString(),
      });

      nameInput.value = '';
    });

    // Task action buttons
    this.element.addEventListener('click', (e) => {
      const target = e.target as HTMLElement;
      const executeBtn = target.closest('.execute-task') as HTMLButtonElement;
      const viewBtn = target.closest('.view-task') as HTMLButtonElement;

      if (executeBtn) {
        const id = executeBtn.dataset.id;
        if (id) this.props.onExecute(id);
      }

      if (viewBtn) {
        const id = viewBtn.dataset.id;
        if (id) this.props.onExecute(id);
      }
    });
  }
}
