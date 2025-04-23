import { readdirSync } from 'fs'
import { join } from 'path'
import { defineEventHandler } from 'h3'

export default defineEventHandler(async () => {
  try {
    const parentDir = join(process.cwd(), '../files')
    const files = readdirSync(parentDir)
    const jsonFiles = files
      .filter(file => file.startsWith('startup_jobs_') && file.endsWith('.json'))
      .sort()
      .reverse()
    
    return jsonFiles
  } catch (error) {
    console.error('Error reading files directory:', error)
    throw createError({
      statusCode: 500,
      message: 'Failed to fetch available files'
    })
  }
}) 