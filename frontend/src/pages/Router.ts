/**
 * BioNexus Frontend - Client-Side Router
 * Hash-based routing for single-page application
 */

import { Component } from '../components/Component';

export type Route = 'dashboard' | 'analysis' | 'results' | 'biokit' | 'nexus' | 'swarm' | 'spannercg';

export interface RouteConfig {
  path: Route;
  component: () => HTMLElement;
}

export class Router {
  private routes: Map<Route, () => HTMLElement> = new Map();
  private container: HTMLElement | null = null;
  private currentRoute: Route = 'dashboard';

  constructor(container: string | HTMLElement) {
    this.container = typeof container === 'string' ? document.querySelector(container) : container;
    if (!this.container) {
      throw new Error('Router container not found');
    }

    window.addEventListener('hashchange', () => this.handleRouteChange());
    this.handleRouteChange();
  }

  register(route: Route, component: () => HTMLElement): void {
    this.routes.set(route, component);
  }

  navigate(route: Route): void {
    this.currentRoute = route;
    window.location.hash = route;
    this.render();
  }

  getCurrentRoute(): Route {
    return this.currentRoute;
  }

  private handleRouteChange(): void {
    const hash = window.location.hash.replace(/^#\/?/, '') as Route;
    if (hash && this.routes.has(hash)) {
      this.currentRoute = hash;
    } else if (!hash || !this.routes.has(hash)) {
      this.currentRoute = 'dashboard';
      window.location.hash = 'dashboard';
    }
    this.render();
  }

  private render(): void {
    if (!this.container) return;

    const componentFactory = this.routes.get(this.currentRoute);
    if (!componentFactory) return;

    this.container.innerHTML = '';
    const element = componentFactory();
    this.container.appendChild(element);
  }
}
