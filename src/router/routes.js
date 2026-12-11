const routes = [
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [
      { path: '', name: 'calculator', component: () => import('@/pages/CalculatorPage.vue') },
      { path: 'scan', name: 'scan', component: () => import('@/pages/ScanPage.vue') },
      { path: 'notebook', name: 'notebook', component: () => import('@/pages/NotebookPage.vue') },
      { path: 'measure', name: 'measure', component: () => import('@/pages/MeasurePage.vue') },
      { path: 'settings', name: 'settings', component: () => import('@/pages/SettingsPage.vue') },
      { path: 'impressum', name: 'imprint', component: () => import('@/pages/ImprintPage.vue') },
    ],
  },

  // Always leave this as last one,
  // but you can also remove it
  {
    path: '/:catchAll(.*)*',
    component: () => import('@/pages/ErrorNotFound.vue'),
  },
]

export default routes
