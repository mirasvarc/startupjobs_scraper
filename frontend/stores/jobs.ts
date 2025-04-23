import { defineStore } from 'pinia'

interface Job {
  title: string
  company: string
  url: string
  is_hot: boolean
  work_type: string
  seniority: string
  salary?: {
    text: string
    amount: number
  }
  skills: {
    key_skills: string[]
    other_skills: string[]
  }
}

interface JobsState {
  jobs: Job[]
  loading: boolean
  error: string | null
  lastUpdated: Date | null
  availableFiles: string[]
  selectedFile: string | null
}

export const useJobsStore = defineStore('jobs', {
  state: (): JobsState => ({
    jobs: [],
    lastUpdated: null,
    loading: false,
    error: null,
    availableFiles: [],
    selectedFile: null
  }),

  getters: {
    totalJobs: (state) => state.jobs.length,
    
    jobsWithSalary: (state) => state.jobs.filter(job => job.salary && job.salary.amount !== null).length,
    
    remoteJobs: (state) => state.jobs.filter(job => job.work_type.toLowerCase() === 'remote').length,
    
    hotJobs: (state) => state.jobs.filter(job => job.is_hot).length,
    
    workTypeStats: (state) => {
      const stats: Record<string, number> = {}
      state.jobs.forEach(job => {
        stats[job.work_type] = (stats[job.work_type] || 0) + 1
      })
      return stats
    },
    
    seniorityStats: (state) => {
      const stats: Record<string, number> = {}
      state.jobs.forEach(job => {
        stats[job.seniority] = (stats[job.seniority] || 0) + 1
      })
      return stats
    },
    
    topSkills: (state) => {
      const skillCounts: Record<string, number> = {}
      state.jobs.forEach(job => {
        job.skills.key_skills.forEach(skill => {
          skillCounts[skill] = (skillCounts[skill] || 0) + 1
        })
        job.skills.other_skills.forEach(skill => {
          skillCounts[skill] = (skillCounts[skill] || 0) + 1
        })
      })
      return Object.entries(skillCounts)
        .sort(([, a], [, b]) => b - a)
        .slice(0, 5)
        .reduce((acc, [key, value]) => ({ ...acc, [key]: value }), {})
    },

    allSkills: (state) => {
      const skillCounts: Record<string, number> = {}
      state.jobs.forEach(job => {
        job.skills.key_skills.forEach(skill => {
          skillCounts[skill] = (skillCounts[skill] || 0) + 1
        })
        job.skills.other_skills.forEach(skill => {
          skillCounts[skill] = (skillCounts[skill] || 0) + 1
        })
      })
      return skillCounts
    },
    
    salaryStats: (state) => {
      const jobsWithSalary = state.jobs.filter(job => job.salary)
      const salaries = jobsWithSalary.map(job => {
        if (!job || !job.salary) return 0
        job.salary.text = job.salary?.text?.replace(/ /g, '')
        const match = job.salary?.text?.match(/\d+/g)
        return match ? parseInt(match[match.length - 1]) : 0
      }).filter(salary => salary > 0)

      return {
        average: salaries.length ? Math.round(salaries.reduce((a, b) => a + b, 0) / salaries.length) : 0,
        highest: Math.max(...salaries, 0),
        count: salaries.length,
        percentage: state.jobs.length ? Math.round((salaries.length / state.jobs.length) * 100) : 0
      }
    }
  },

  actions: {
    async fetchJobs() {
      this.loading = true
      this.error = null
      
      try {
        // TODO: Replace with actual API call
        const response = await fetch('/api/jobs')
        if (!response.ok) throw new Error('Failed to fetch jobs')
        const data = await response.json()
        this.jobs = data.jobs
        this.lastUpdated = data.lastUpdated
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'An error occurred'
        console.error('Error fetching jobs:', error)
      } finally {
        this.loading = false
      }
    },

    async searchJobs(query: string) {
      this.loading = true
      this.error = null
      
      try {
        // TODO: Replace with actual API call
        const response = await fetch(`/api/jobs/search?q=${encodeURIComponent(query)}`)
        if (!response.ok) throw new Error('Failed to search jobs')
        this.jobs = await response.json()
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'An error occurred'
        console.error('Error searching jobs:', error)
      } finally {
        this.loading = false
      }
    },

    getRelatedSkills(skillName: string): string[] {
      const relatedSkills = new Map<string, number>()
      
      // Find jobs that contain the target skill
      const jobsWithSkill = this.jobs.filter(job => 
        job.skills.key_skills.includes(skillName) || 
        job.skills.other_skills.includes(skillName)
      )
      
      // Count co-occurrences of other skills
      jobsWithSkill.forEach(job => {
        const allSkills = [...job.skills.key_skills, ...job.skills.other_skills]
        allSkills.forEach(skill => {
          if (skill !== skillName) {
            relatedSkills.set(skill, (relatedSkills.get(skill) || 0) + 1)
          }
        })
      })
      
      // Sort by frequency and return top 5
      return Array.from(relatedSkills.entries())
        .sort(([, a], [, b]) => b - a)
        .slice(0, 5)
        .map(([skill]) => skill)
    },

    async fetchAvailableFiles() {
      try {
        const response = await fetch('/api/files')
        if (!response.ok) throw new Error('Failed to fetch available files')
        this.availableFiles = await response.json()
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'An error occurred'
        console.error('Error fetching available files:', error)
      }
    },

    async loadFile(filename: string) {
      this.loading = true
      this.error = null
      
      try {
        const response = await fetch(`/api/jobs/file/${filename}`)
        if (!response.ok) throw new Error('Failed to load file')
        const data = await response.json()
        this.jobs = data.jobs
        this.lastUpdated = data.lastUpdated
        this.selectedFile = filename
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'An error occurred'
        console.error('Error loading file:', error)
      } finally {
        this.loading = false
      }
    }
  }
}) 