import { readFileSync } from 'fs'
import { join } from 'path'
import { defineEventHandler, getQuery } from 'h3'

export default defineEventHandler(async (event) => {
  try {
    const query = getQuery(event)
    const searchQuery = query.q as string

    if (!searchQuery) {
      throw createError({
        statusCode: 400,
        message: 'Search query is required'
      })
    }

    // Get the latest JSON file from the parent directory
    const parentDir = join(process.cwd(), '..')
    const files = require('fs').readdirSync(parentDir)
    const jsonFiles = files.filter((file: string) => file.startsWith('startup_jobs_') && file.endsWith('.json'))
    const latestFile = jsonFiles.sort().reverse()[0]
    
    if (!latestFile) {
      throw new Error('No job data files found')
    }

    const filePath = join(parentDir, latestFile)
    const fileContent = readFileSync(filePath, 'utf-8')
    const data = JSON.parse(fileContent)

    // Perform the search
    const searchLower = searchQuery.toLowerCase()
    const results = data.jobs.filter((job: any) => 
      job.title.toLowerCase().includes(searchLower) ||
      job.company.toLowerCase().includes(searchLower) ||
      job.skills.key_skills.some((skill: string) => skill.toLowerCase().includes(searchLower)) ||
      job.skills.other_skills.some((skill: string) => skill.toLowerCase().includes(searchLower))
    )

    return {
      query: searchQuery,
      results,
      total: results.length
    }
  } catch (error) {
    console.error('Error searching jobs:', error)
    throw createError({
      statusCode: 500,
      message: 'Failed to search jobs'
    })
  }
}) 