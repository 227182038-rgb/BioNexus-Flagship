/**
 * BioNexus Flagship - Main Entry Point
 * Bootstrap the application, initialize router, and register all pages
 */

import './styles/reset.css';
import './styles/theme.css';
import './styles/utilities.css';
import './styles/components.css';

import { appStore } from './state/store';
import { apiService } from './services/api-service';
import { Router, Route } from './pages/Router';
import { DashboardPage } from './pages/DashboardPage';
import { AnalysisPage } from './pages/AnalysisPage';
import { BioKitPage } from './pages/BioKitPage';
import { NexusPage } from './pages/NexusPage';
import { SwarmPage } from './pages/SwarmPage';
import { SpannerCGPage } from './pages/SpannerCGPage';
import { ResultsPage } from './pages/ResultsPage';

/**
 * Main application bootstrap
 */
function initializeApp(): void {
  console.log('Initializing BioNexus Flagship...');

  // Initialize API client
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  apiService['baseUrl'] = API_BASE_URL;

  // Set up global error handling
  window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    appStore.addNotification('error', `Application error: ${event.error?.message ?? 'Unknown error'}`);
  });

  window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
    appStore.addNotification('error', `Unhandled rejection: ${String(event.reason)}`);
  });

  // Initialize router with all pages
  const router = new Router('#app-router');

  router.register('dashboard', () => {
    const page = new DashboardPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  router.register('analysis', () => {
    const page = new AnalysisPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  router.register('biokit', () => {
    const page = new BioKitPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  router.register('nexus', () => {
    const page = new NexusPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  router.register('swarm', () => {
    const page = new SwarmPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  router.register('spannercg', () => {
    const page = new SpannerCGPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  router.register('results', () => {
    const page = new ResultsPage();
    const el = document.createElement('div');
    page.mount(el);
    return el;
  });

  // Expose router globally for page navigation
  (window as any).router = router;
  (window as any).apiService = apiService;
  (window as any).appStore = appStore;

  // Initial health check
  apiService.healthCheck().then((health) => {
    console.log('Backend health:', health.status);
  }).catch(() => {
    console.warn('Backend not available - running in offline mode');
    appStore.addNotification('warning', 'Backend not available. Some features may be limited.');
  });

  console.log('BioNexus Flagship initialized successfully');
}

/**
 * Handle DOMContentLoaded
 */
document.addEventListener('DOMContentLoaded', () => {
  initializeApp();
});

/**
 * Initialize app when script loads (in case DOMContentLoaded has already fired)
 */
if (document.readyState === 'complete' || document.readyState === 'interactive') {
  initializeApp();
}
