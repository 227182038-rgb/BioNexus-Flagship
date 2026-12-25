/**
 * BioNexus Frontend - Teamwork Session Component
 * Multi-agent collaboration sessions with shared context
 */

import { Component } from './Component';
import type { TeamworkSession } from '../state/store';

export interface TeamworkProps extends ComponentProps {
  sessions: TeamworkSession[];
  onCreate: (session: Partial<TeamworkSession>) => void;
  onJoin: (sessionId: string) => void;
}

export class TeamworkSession extends Component {
  private props: TeamworkProps;

  constructor(props: TeamworkProps) {
    super(props);
    this.props = {
      sessions: [],
      onCreate: () => {},
      onJoin: () => {},
      ...props,
    };
  }

  render(): string {
    const { sessions } = this.props;

    return this.html`
      <div class="teamwork card padded shadow-md">
        <div class="card-header flex justify-between items-center">
          <h3 class="card-title">Teamwork Sessions</h3>
          <span class="session-count">${sessions.length} sessions</span>
        </div>

        <div class="teamwork-body">
          <!-- Active Sessions -->
          <div class="sessions-list">
            ${sessions.length > 0
              ? sessions.map((s) => this.renderSessionCard(s)).join('')
              : this.html`
                <div class="empty-sessions card padded shadow-sm text-center">
                  <div class="empty-icon">👥</div>
                  <p>No teamwork sessions yet</p>
                </div>
              `}
          </div>

          <!-- Create Session -->
          <div class="create-session mt-6 card padded shadow-sm">
            <h4 class="section-title">Create Teamwork Session</h4>
            <div class="form-group mb-3">
              <label class="form-label">Session Name</label>
              <input type="text" id="session-name" class="form-input" placeholder="e.g., BRCA1 Analysis Team" />
            </div>
            <div class="form-group mb-3">
              <label class="form-label">Description</label>
              <textarea id="session-desc" class="form-textarea" rows="2" placeholder="Describe the team's objective"></textarea>
            </div>
            <button id="create-session-btn" class="btn btn-primary">Create Session</button>
          </div>
        </div>
      </div>
    `;
  }

  private renderSessionCard(session: TeamworkSession): string {
    const statusColors: Record<string, string> = {
      forming: 'var(--color-warning-500)',
      active: 'var(--color-primary-500)',
      completed: 'var(--color-success-500)',
      failed: 'var(--color-error-500)',
    };

    return this.html`
      <div class="session-card card padded shadow-sm" data-id="${session.id}">
        <div class="session-header flex justify-between items-start">
          <div>
            <span class="session-name">${session.name}</span>
            <span class="session-status" style="color: ${statusColors[session.status]}">
              ● ${session.status}
            </span>
          </div>
          <span class="member-count">${session.members.length} members</span>
        </div>
        <div class="session-body mt-3">
          <p class="session-desc text-secondary text-sm">${session.description}</p>
          <div class="session-members flex gap-2 mb-3">
            ${session.members.map((m) => this.html`<span class="member-badge">${m.name}</span>`).join('')}
          </div>
        </div>
        <div class="session-actions flex gap-2">
          <button class="btn btn-primary btn-sm join-session" data-id="${session.id}">Join</button>
          <button class="btn btn-secondary btn-sm view-session" data-id="${session.id}">View</button>
        </div>
      </div>
    `;
  }

  protected afterMount(): void {
    if (!this.element) return;

    const createBtn = this.element.querySelector('#create-session-btn') as HTMLButtonElement;
    const nameInput = this.element.querySelector('#session-name') as HTMLInputElement;
    const descInput = this.element.querySelector('#session-desc') as HTMLTextAreaElement;

    createBtn.addEventListener('click', () => {
      const name = nameInput.value.trim();
      const desc = descInput.value.trim();

      if (!name) return;

      this.props.onCreate({
        name,
        description: desc,
        status: 'forming',
        members: [],
        sharedContext: {},
      });

      nameInput.value = '';
      descInput.value = '';
    });

    // Session action buttons
    this.element.addEventListener('click', (e) => {
      const target = e.target as HTMLElement;
      const joinBtn = target.closest('.join-session') as HTMLButtonElement;
      const viewBtn = target.closest('.view-session') as HTMLButtonElement;

      if (joinBtn) {
        const id = joinBtn.dataset.id;
        if (id) this.props.onJoin(id);
      }

      if (viewBtn) {
        const id = viewBtn.dataset.id;
        if (id) this.props.onJoin(id);
      }
    });
  }
}
