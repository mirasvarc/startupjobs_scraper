// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  devtools: { enabled: true },

  modules: [
    '@nuxtjs/tailwindcss',
    '@pinia/nuxt',
    '@vueuse/nuxt'
  ],

  runtimeConfig: {
    // Directory containing startup_jobs_*.json files.
    // Defaults to ../files relative to the server cwd; override with NUXT_DATA_DIR.
    dataDir: ''
  },

  app: {
    head: {
      title: 'StartupJobs Scraper',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
      ]
    }
  },

  compatibilityDate: '2025-04-18'
})