import { readFileSync } from 'fs'
import { join } from 'path'
import { defineEventHandler, getRouterParam } from 'h3'

export default defineEventHandler(async (event) => {
  try {
    const filename = getRouterParam(event, 'filename')
    if (!filename) {
      throw createError({
        statusCode: 400,
        message: 'Filename is required'
      })
    }

    const filePath = join(process.cwd(), '../files', filename)
    const fileContent = readFileSync(filePath, 'utf-8')
    const data = JSON.parse(fileContent)

    return {
      jobs: data.jobs,
      lastUpdated: new Date(data.metadata.scrape_date)
    }
  } catch (error) {
    console.error('Error reading job data file:', error)
    throw createError({
      statusCode: 500,
      message: 'Failed to load job data file'
    })
  }
}) 