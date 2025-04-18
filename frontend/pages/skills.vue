<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold">Skills Analysis</h2>
      <NuxtLink to="/statistics" class="text-indigo-600 hover:text-indigo-800">
        ← Back to Statistics
      </NuxtLink>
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
      <!-- Search and Filter -->
      <div class="mb-6">
        <div class="flex gap-4">
          <div class="flex-1">
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Search skills..."
              class="w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
          <select
            v-model="sortBy"
            class="px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            <option value="count">Sort by Count</option>
            <option value="name">Sort by Name</option>
          </select>
        </div>
      </div>

      <!-- Skills Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div
          v-for="skill in filteredAndSortedSkills"
          :key="skill.name"
          class="bg-white p-6 rounded-lg shadow hover:shadow-md transition-shadow"
        >
          <div class="flex justify-between items-start mb-4">
            <h3 class="text-lg font-medium text-gray-900">{{ skill.name }}</h3>
            <span class="text-sm font-medium text-indigo-600">{{ skill.count }} mentions</span>
          </div>
          
          <div class="space-y-4">
            <!-- Progress Bar -->
            <div class="w-full bg-gray-200 rounded-full h-2.5">
              <div
                class="bg-indigo-600 h-2.5 rounded-full"
                :style="{ width: `${(skill.count / maxSkillCount) * 100}%` }"
              ></div>
            </div>

            <!-- Percentage -->
            <div class="text-sm text-gray-600">
              {{ ((skill.count / totalJobs) * 100).toFixed(1) }}% of all jobs
            </div>

            <!-- Related Skills -->
            <div v-if="skill.relatedSkills && skill.relatedSkills.length > 0" class="mt-4">
              <h4 class="text-sm font-medium text-gray-700 mb-2">Often mentioned together with:</h4>
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="relatedSkill in skill.relatedSkills"
                  :key="relatedSkill"
                  class="px-2 py-1 bg-gray-100 text-gray-700 text-sm rounded-full"
                >
                  {{ relatedSkill }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- No Results -->
      <div
        v-if="filteredAndSortedSkills.length === 0"
        class="text-center py-12 text-gray-500"
      >
        No skills found matching your search criteria.
      </div>
    </template>
  </div>
</template>

<script setup>
import { useJobsStore } from '~/stores/jobs'

const store = useJobsStore()
const { loading, error } = storeToRefs(store)

// State
const searchQuery = ref('')
const sortBy = ref('count')

// Computed properties from the store
const totalJobs = computed(() => store.totalJobs)
const allSkills = computed(() => store.allSkills)
const maxSkillCount = computed(() => {
  return Math.max(...Object.values(allSkills.value))
})

// Filter and sort skills
const filteredAndSortedSkills = computed(() => {
  let skills = Object.entries(allSkills.value)
    .map(([name, count]) => ({
      name,
      count,
      relatedSkills: store.getRelatedSkills(name)
    }))

  // Apply search filter
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    skills = skills.filter(skill => 
      skill.name.toLowerCase().includes(query)
    )
  }

  // Apply sorting
  skills.sort((a, b) => {
    if (sortBy.value === 'count') {
      return b.count - a.count
    } else {
      return a.name.localeCompare(b.name)
    }
  })

  return skills
})

// Fetch jobs data when the component is mounted
onMounted(async () => {
  await store.fetchJobs()
})
</script> 