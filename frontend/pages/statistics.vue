<template>
  <div>
    <h2 class="text-2xl font-bold mb-6">Statistics</h2>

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
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <!-- Work Type Distribution -->
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Work Type Distribution</h3>
          <div class="space-y-4">
            <div v-for="(count, type) in workTypeStats" :key="type" class="flex items-center">
              <div class="flex-1">
                <div class="flex justify-between mb-1">
                  <span class="text-sm font-medium text-gray-700">{{ type }}</span>
                  <span class="text-sm font-medium text-gray-700">{{ count }} jobs</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-2.5">
                  <div
                    class="bg-indigo-600 h-2.5 rounded-full"
                    :style="{ width: `${(count / totalJobs) * 100}%` }"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Seniority Distribution -->
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Seniority Distribution</h3>
          <div class="space-y-4">
            <div v-for="(count, level) in seniorityStats" :key="level" class="flex items-center">
              <div class="flex-1">
                <div class="flex justify-between mb-1">
                  <span class="text-sm font-medium text-gray-700">{{ level }}</span>
                  <span class="text-sm font-medium text-gray-700">{{ count }} jobs</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-2.5">
                  <div
                    class="bg-green-600 h-2.5 rounded-full"
                    :style="{ width: `${(count / totalJobs) * 100}%` }"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Top Skills -->
        <div class="bg-white p-6 rounded-lg shadow">
          <div class="flex justify-between items-center mb-4">
            <h3 class="text-lg font-medium text-gray-900">Top Skills</h3>
            <NuxtLink to="/skills" class="text-sm text-indigo-600 hover:text-indigo-800">
              View all skills →
            </NuxtLink>
          </div>
          <div class="space-y-4">
            <div v-for="(count, skill) in topSkills" :key="skill" class="flex items-center">
              <div class="flex-1">
                <div class="flex justify-between mb-1">
                  <span class="text-sm font-medium text-gray-700">{{ skill }}</span>
                  <span class="text-sm font-medium text-gray-700">{{ count }} mentions</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-2.5">
                  <div
                    class="bg-blue-600 h-2.5 rounded-full"
                    :style="{ width: `${(count / maxSkillCount) * 100}%` }"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Salary Statistics -->
        <div class="bg-white p-6 rounded-lg shadow">
          <div class="flex justify-between items-center mb-4">
            <h3 class="text-lg font-medium text-gray-900">Salary Statistics</h3>
            <NuxtLink to="/salary" class="text-sm text-indigo-600 hover:text-indigo-800">
              View detailed analysis →
            </NuxtLink>
          </div>
          <div class="space-y-4">
            <div class="flex justify-between items-center">
              <span class="text-sm font-medium text-gray-700">Average Salary</span>
              <span class="text-sm font-medium text-gray-900">{{ formatSalary(salaryStats.average) }} Kč</span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-sm font-medium text-gray-700">Highest Salary</span>
              <span class="text-sm font-medium text-gray-900">{{ formatSalary(salaryStats.highest) }} Kč</span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-sm font-medium text-gray-700">Jobs with Salary Info</span>
              <span class="text-sm font-medium text-gray-900">{{ salaryStats.count }} ({{ salaryStats.percentage }}%)</span>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { useJobsStore } from '~/stores/jobs'

const store = useJobsStore()
const { loading, error } = storeToRefs(store)

// Computed properties from the store
const totalJobs = computed(() => store.totalJobs)
const workTypeStats = computed(() => store.workTypeStats)
const seniorityStats = computed(() => store.seniorityStats)
const topSkills = computed(() => store.topSkills)
const salaryStats = computed(() => store.salaryStats)

// Compute the maximum skill count for percentage calculations
const maxSkillCount = computed(() => {
  return Math.max(...Object.values(topSkills.value))
})

// Helper function to format salary numbers
const formatSalary = (value) => {
  return new Intl.NumberFormat('cs-CZ').format(value)
}

// Fetch jobs data when the component is mounted
onMounted(async () => {
  await store.fetchJobs()
})
</script> 