export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  ssr: false,
  devtools: { enabled: false },
  telemetry: false,
  runtimeConfig: {
    public: { apiBase: '' },
  },
  app: {
    head: {
      htmlAttrs: { lang: 'ru' },
      title: 'Журнал инцидентов',
      link: [{ rel: 'icon', href: '/logo.svg', type: 'image/svg+xml' }],
    },
  },
  routeRules: {
    '/api/**': { proxy: `${process.env.API_PROXY_TARGET || 'http://127.0.0.1:8000'}/api/**` },
  },
})
