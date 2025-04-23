<template>
  <div class="min-h-screen bg-gray-100">
    <nav class="bg-white shadow-lg">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <h1 class="text-xl font-bold text-gray-800">StartupJobs Scraper</h1>
            <div class="hidden sm:ml-6 sm:flex sm:space-x-8">
              <NuxtLink to="/" class="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium">
                Dashboard
              </NuxtLink>
              <NuxtLink to="/jobs" class="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium">
                Jobs
              </NuxtLink>
              <NuxtLink to="/statistics" class="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium">
                Statistics
              </NuxtLink>
            </div>
          </div>
          <div class="flex items-center space-x-4">
            <select
              v-model="selectedFile"
              class="rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
              @change="handleFileChange"
            >
              <option value="">Select a file</option>
              <option v-for="file in availableFiles" :key="file" :value="file">
                {{ formatFileName(file) }}
              </option>
            </select>
            <p class="text-sm text-gray-500">Last updated: {{ lastUpdated ? new Date(lastUpdated).toLocaleString('cs-CZ', { day: '2-digit', month: '2-digit', year: 'numeric' }).replace(/\. /g, '.') : 'Never' }}</p>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <slot />
    </main>
  </div>
</template> 

<script setup>
const jobsStore = useJobsStore()
const { lastUpdated, availableFiles, selectedFile } = storeToRefs(jobsStore)

const formatFileName = (filename) => {
  // Extract date from filename (startup_jobs_YYYYMMDD_HHMMSS.json)
  const dateMatch = filename.match(/startup_jobs_(\d{8})_\d{6}\.json/)
  if (!dateMatch) return filename
  
  const dateStr = dateMatch[1]
  const year = dateStr.substring(0, 4)
  const month = dateStr.substring(4, 6)
  const day = dateStr.substring(6, 8)
  
  return `${day}.${month}.${year}`
}

const handleFileChange = async () => {
  if (selectedFile.value) {
    await jobsStore.loadFile(selectedFile.value)
  }
}

onMounted(async () => {
  await jobsStore.fetchAvailableFiles()
  if (availableFiles.value.length > 0) {
    selectedFile.value = availableFiles.value[0]
    await jobsStore.loadFile(selectedFile.value)
  }
})
</script>