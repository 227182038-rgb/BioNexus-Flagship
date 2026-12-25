/**
 * BioNexus Frontend - Agent Swarm Page
 * Multi-agent swarm coordination with teamwork and fan-out
 */

import { Component } from '../components/Component';
import { AgentSwarm } from '../components/AgentSwarm';
import { TeamworkSession } from '../components/TeamworkSession';
import { FanOutTasks } from '../components/FanOutTasks';
import { appStore } from '../state/store';
import { apiService } from '../services/api-service';

export class SwarmPage extends Component {
  private agentSwarm: AgentSwarm | null = null;
  private teamworkSession: TeamworkSession | null = null;
  private fanOutTasks: FanOutTasks | null = null;

  render(): string {
    return this.html`
      <div class="page swarm-page">
        <header class="page-header mb-6">
          <h1 class="page-title">Agent Swarm</h3>
          <p class="page-subtitle">Multi-agent coordination: swarm, teamwork, fan-out</p>
        </header>

        <!-- Agent Swarm -->
        <div id="agent-swarm-container"></div>

        <!-- Teamwork Sessions -->
        <div id="teamwork-container" class="mt-6"></div>

        <!-- Fan-Out Tasks -->
        <div id="fanout-container" class="mt-6"></div>
      </div>
    `;
  }

  protected afterMount(): void {
    // Initialize Agent Swarm
    const swarmContainer = this.element?.querySelector('#agent-swarm-container');
    if (swarmContainer) {
      this.agentSwarm = new AgentSwarm({
        members: [],
        onRegister: async (member) => {
          try {
            await apiService.registerSwarmMember(member);
            appStore.setSwarmMember(member.name || 'unknown', {
              name: member.name,
              type: member.type,
              status: 'idle',
              currentTask: null,
              tasksCompleted: 0,
              lastActive: new Date().toISOString(),
            });
            appStore.addNotification('success', `Agent ${member.name} registered`);
          } catch (error) {
            appStore.addNotification('error', `Registration failed: ${error}`);
          }
        },
        onUpdate: async (id, updates) => {
          try {
            await apiService.updateSwarmMember(id, updates);
          } catch (error) {
            appStore.addNotification('error', `Update failed: ${error}`);
          }
        },
      });
      this.agentSwarm.mount(swarmContainer);
    }

    // Initialize Teamwork Sessions
    const teamworkContainer = this.element?.querySelector('#teamwork-container');
    if (teamworkContainer) {
      this.teamworkSession = new TeamworkSession({
        sessions: [],
        onCreate: async (session) => {
          try {
            await apiService.createTeamworkSession(session);
            appStore.addNotification('success', `Teamwork session "${session.name}" created`);
          } catch (error) {
            appStore.addNotification('error', `Session creation failed: ${error}`);
          }
        },
        onJoin: (sessionId) => {
          appStore.addNotification('info', `Joined session ${sessionId}`);
        },
      });
      this.teamworkSession.mount(teamworkContainer);
    }

    // Initialize Fan-Out Tasks
    const fanoutContainer = this.element?.querySelector('#fanout-container');
    if (fanoutContainer) {
      this.fanOutTasks = new FanOutTasks({
        tasks: [],
        onCreate: async (task) => {
          try {
            await apiService.createFanOutTask(task);
            appStore.addNotification('success', `Fan-out task "${task.name}" distributed to ${task.targetAgents.length} agents`);

            // Auto-execute
            await apiService.executeFanOut(task.name);
          } catch (error) {
            appStore.addNotification('error', `Fan-out failed: ${error}`);
          }
        },
        onExecute: async (taskId) => {
          try {
            await apiService.executeFanOut(taskId);
            appStore.addNotification('success', `Task ${taskId} executed`);
          } catch (error) {
            appStore.addNotification('error', `Execution failed: ${error}`);
          }
        },
      });
      this.fanOutTasks.mount(fanoutContainer);
    }

    // Load existing swarm members
    apiService.listSwarmMembers().catch(() => {
      // Silent fail
    });
  }

  unmount(): void {
    super.unmount();
  }
}
