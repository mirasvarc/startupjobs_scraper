<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold">Salary Analysis</h2>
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
      <!-- Summary Cards -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-sm font-medium text-gray-500">Average Salary</h3>
          <p class="mt-2 text-3xl font-semibold text-gray-900">{{ formatSalary(salaryStats.average) }} Kč</p>
        </div>
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-sm font-medium text-gray-500">Highest Salary</h3>
          <p class="mt-2 text-3xl font-semibold text-gray-900">{{ formatSalary(salaryStats.highest) }} Kč</p>
        </div>
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-sm font-medium text-gray-500">Jobs with Salary Info</h3>
          <p class="mt-2 text-3xl font-semibold text-gray-900">{{ salaryStats.count }}</p>
        </div>
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-sm font-medium text-gray-500">Salary Disclosure Rate</h3>
          <p class="mt-2 text-3xl font-semibold text-gray-900">{{ salaryStats.percentage }}%</p>
        </div>
      </div>

      <!-- Charts Grid -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Salary Distribution -->
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Salary Distribution</h3>
          <div class="h-80">
            <canvas ref="distributionChart"></canvas>
          </div>
        </div>

        <!-- Salary by Work Type -->
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Average Salary by Work Type</h3>
          <div class="h-80">
            <canvas ref="workTypeChart"></canvas>
          </div>
        </div>

        <!-- Salary by Seniority -->
        <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Average Salary by Seniority</h3>
          <div class="h-80">
            <canvas ref="seniorityChart"></canvas>
          </div>
        </div>

        <!-- Salary Range Distribution -->
        <!-- <div class="bg-white p-6 rounded-lg shadow">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Salary Range Distribution</h3>
          <div class="h-80">
            <canvas ref="rangeChart"></canvas>
          </div>
        </div> -->
      </div>

      <!-- Detailed Salary Table -->
      <div class="mt-8 bg-white rounded-lg shadow overflow-hidden">
        <div class="px-6 py-4 border-b border-gray-200">
          <h3 class="text-lg font-medium text-gray-900">Salary Details</h3>
        </div>
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Range</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Count</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Percentage</th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="(count, range) in salaryRanges" :key="range">
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ range }}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ count }}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ ((count / salaryStats.count) * 100).toFixed(1) }}%
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { useJobsStore } from '~/stores/jobs'
import { Bar, Doughnut } from 'vue-chartjs'
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale } from 'chart.js'


ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale)

const store = useJobsStore()
const { loading, error } = storeToRefs(store)

// Chart refs
const distributionChart = ref(null)
const workTypeChart = ref(null)
const seniorityChart = ref(null)
const rangeChart = ref(null)

// Computed properties from the store
const salaryStats = computed(() => store.salaryStats)
const jobs = computed(() => store.jobs)

// Salary ranges for distribution
const salaryRanges = computed(() => {
  const ranges = {
    '0-30k': 0,
    '30k-50k': 0,
    '50k-70k': 0,
    '70k-90k': 0,
    '90k-110k': 0,
    '110k+': 0
  }

  jobs.value.forEach(job => {
    if (job.salary?.amount) {
      const amount = job.salary.amount
      if (amount <= 30000) ranges['0-30k']++
      else if (amount <= 50000) ranges['30k-50k']++
      else if (amount <= 70000) ranges['50k-70k']++
      else if (amount <= 90000) ranges['70k-90k']++
      else if (amount <= 110000) ranges['90k-110k']++
      else ranges['110k+']++
    }
  })

  return ranges
})

// Helper function to format salary numbers
const formatSalary = (value) => {
  return new Intl.NumberFormat('cs-CZ').format(value)
}

// Initialize charts
const initializeCharts = () => {
  // Salary Distribution Chart
  new ChartJS(distributionChart.value, {
    type: 'bar',
    data: {
      labels: Object.keys(salaryRanges.value),
      datasets: [{
        label: 'Number of Jobs',
        data: Object.values(salaryRanges.value),
        backgroundColor: 'rgba(79, 70, 229, 0.2)',
        borderColor: 'rgb(79, 70, 229)',
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            stepSize: 1
          }
        }
      }
    }
  })

  // Average Salary by Work Type
  const workTypeSalaries = {}
  jobs.value.forEach(job => {
    if (job.salary?.amount) {
      if (!workTypeSalaries[job.work_type]) {
        workTypeSalaries[job.work_type] = { total: 0, count: 0 }
      }
      workTypeSalaries[job.work_type].total += job.salary.amount
      workTypeSalaries[job.work_type].count++
    }
  })

  const workTypeData = Object.entries(workTypeSalaries).map(([type, data]) => ({
    type,
    average: Math.round(data.total / data.count)
  }))

  new ChartJS(workTypeChart.value, {
    type: 'bar',
    data: {
      labels: workTypeData.map(d => d.type),
      datasets: [{
        label: 'Average Salary (Kč)',
        data: workTypeData.map(d => d.average),
        backgroundColor: 'rgba(16, 185, 129, 0.2)',
        borderColor: 'rgb(16, 185, 129)',
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            callback: value => formatSalary(value)
          }
        }
      }
    }
  })

  // Average Salary by Seniority
  const senioritySalaries = {}
  jobs.value.forEach(job => {
    if (job.salary?.amount) {
      if (!senioritySalaries[job.seniority]) {
        senioritySalaries[job.seniority] = { total: 0, count: 0 }
      }
      senioritySalaries[job.seniority].total += job.salary.amount
      senioritySalaries[job.seniority].count++
    }
  })

  const seniorityData = Object.entries(senioritySalaries).map(([level, data]) => ({
    level,
    average: Math.round(data.total / data.count)
  }))

  new ChartJS(seniorityChart.value, {
    type: 'bar',
    data: {
      labels: seniorityData.map(d => d.level),
      datasets: [{
        label: 'Average Salary (Kč)',
        data: seniorityData.map(d => d.average),
        backgroundColor: 'rgba(245, 158, 11, 0.2)',
        borderColor: 'rgb(245, 158, 11)',
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            callback: value => formatSalary(value)
          }
        }
      }
    }
  })

  // Salary Range Distribution
  const ranges = Object.keys(salaryRanges.value)
  const counts = Object.values(salaryRanges.value)
  const total = counts.reduce((a, b) => a + b, 0)

  new ChartJS(rangeChart.value, {
    type: 'bar',
    data: {
      labels: ranges,
      datasets: [{
        label: 'Number of Jobs',
        data: counts,
        backgroundColor: 'rgba(59, 130, 246, 0.2)',
        borderColor: 'rgb(59, 130, 246)',
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top'
        },
        tooltip: {
          callbacks: {
            label: (context) => {
              const value = context.raw
              const percentage = ((value / total) * 100).toFixed(1)
              return `${context.label}: ${value} jobs (${percentage}%)`
            }
          }
        }
      }
    }
  })
}

// Fetch jobs data and initialize charts when the component is mounted
onMounted(async () => {
  await store.fetchJobs()
  nextTick(() => {
    initializeCharts()
  })
})
</script> 