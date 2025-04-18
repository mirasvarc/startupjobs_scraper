<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h2 class="text-2xl font-bold">Jobs</h2>
      <div class="flex space-x-4">
        <div class="relative">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search jobs..."
            class="rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
            @input="debouncedSearch"
          />
        </div>
        <select
          v-model="selectedWorkType"
          class="rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
        >
          <option value="">All Work Types</option>
          <option value="remote">Remote</option>
          <option value="hybrid">Hybrid</option>
          <option value="onsite">On-site</option>
        </select>
        <select
          v-model="selectedSeniority"
          class="rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
        >
          <option value="">All Seniority</option>
          <option value="junior">Junior</option>
          <option value="mid">Mid</option>
          <option value="senior">Senior</option>
          <option value="lead">Lead</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
    </div>

    <div v-else-if="error" class="bg-red-50 p-4 rounded-md">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
          </svg>
        </div>
        <div class="ml-3">
          <h3 class="text-sm font-medium text-red-800">Error loading data</h3>
          <p class="mt-1 text-sm text-red-700">{{ error }}</p>
        </div>
      </div>
    </div>

    <template v-else>
      <!-- Jobs List -->
      <div class="bg-white shadow overflow-hidden sm:rounded-md">
        <ul class="divide-y divide-gray-200">
          <li v-for="job in filteredJobs" :key="job.url" class="px-6 py-4 hover:bg-gray-50">
            <div class="flex items-center justify-between">
              <div class="flex-1 min-w-0">
                <div class="flex items-center">
                  <p class="text-lg font-medium text-indigo-600 truncate">
                    {{ job.title }}
                  </p>
                  <span v-if="job.is_hot" class="ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                    HOT
                  </span>
                </div>
                <p class="mt-1 text-sm text-gray-500">
                  {{ job.company }}
                </p>
                <div class="mt-2 flex items-center text-sm text-gray-500">
                  <span class="mr-4">{{ job.work_type }}</span>
                  <span class="mr-4">{{ job.seniority }}</span>
                  <span v-if="job.salary">{{ job.salary.text }}</span>
                </div>
                <div class="mt-2 flex flex-wrap gap-2">
                  <span
                    v-for="skill in job.skills.key_skills"
                    :key="skill"
                    class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800"
                  >
                    {{ skill }}
                  </span>
                </div>
              </div>
              <div class="ml-4 flex-shrink-0">
                <a
                  :href="job.url"
                  target="_blank"
                  class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700"
                >
                  Apply
                </a>
              </div>
            </div>
          </li>
        </ul>
      </div>

      <!-- Empty State -->
      <div v-if="filteredJobs.length === 0" class="text-center py-12">
        <svg
          class="mx-auto h-12 w-12 text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No jobs found</h3>
        <p class="mt-1 text-sm text-gray-500">
          Try adjusting your search or filter criteria
        </p>
      </div>
    </template>
  </div>
</template>

<script setup>
import { useJobsStore } from '~/stores/jobs'
import { useDebounceFn } from '@vueuse/core'

const store = useJobsStore()
const { loading, error } = storeToRefs(store)

const searchQuery = ref('')
const selectedWorkType = ref('')
const selectedSeniority = ref('')

// Create a debounced search function
const debouncedSearch = useDebounceFn(async (value) => {
  if (value) {
    await store.searchJobs(value)
  } else {
    await store.fetchJobs()
  }
}, 300)

// Computed property for filtered jobs
const filteredJobs = computed(() => {
  let jobs = store.jobs

  if (selectedWorkType.value) {
    jobs = jobs.filter(job => 
      job.work_type.toLowerCase() === selectedWorkType.value.toLowerCase()
    )
  }

  if (selectedSeniority.value) {
    jobs = jobs.filter(job => 
      job.seniority.toLowerCase() === selectedSeniority.value.toLowerCase()
    )
  }

  return jobs
})

// Fetch jobs data when the component is mounted
onMounted(async () => {
  await store.fetchJobs()
})
</script> 