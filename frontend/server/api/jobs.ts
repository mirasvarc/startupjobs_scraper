import { readFileSync, readdirSync } from 'fs'
import { join } from 'path'
import { defineEventHandler, getQuery, createError } from 'h3'

export default defineEventHandler(async (event) => {
  try {
    // Get the latest JSON file from the parent directory
    const parentDir = join(process.cwd(), '../files')
    const files = readdirSync(parentDir)
    const jsonFiles = files.filter((file: string) => file.startsWith('startup_jobs_') && file.endsWith('.json'))
    const latestFile = jsonFiles.sort().reverse()[0]
    
    if (!latestFile) {
      throw createError({
        statusCode: 404,
        message: 'No job data files found'
      })
    }

    const filePath = join(parentDir, latestFile)
    const fileContent = readFileSync(filePath, 'utf-8')
    const data = JSON.parse(fileContent)

    // Get query parameters
    const query = getQuery(event)
    const searchQuery = query.q as string

    // If there's a search query, filter the jobs
    if (searchQuery) {
      const searchLower = searchQuery.toLowerCase()
      data.jobs = data.jobs.filter((job: any) => 
        job.title.toLowerCase().includes(searchLower) ||
        job.company.toLowerCase().includes(searchLower) ||
        job.skills.key_skills.some((skill: string) => skill.toLowerCase().includes(searchLower)) ||
        job.skills.other_skills.some((skill: string) => skill.toLowerCase().includes(searchLower))
      )
    }

    const lastUpdated = new Date(data.metadata.scrape_date)

    return {
      jobs: data.jobs,
      lastUpdated: lastUpdated
    }
  } catch (error) {
    console.error('Error reading jobs data:', error)
    throw createError({
      statusCode: 500,
      message: 'Failed to fetch jobs data'
    })
  }
}) 