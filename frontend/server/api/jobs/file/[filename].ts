import { defineEventHandler, getRouterParam, createError } from 'h3'
import { readJobFile } from '../../../utils/jobsData'

export default defineEventHandler(async (event) => {
  const filename = getRouterParam(event, 'filename')
  if (!filename) {
    throw createError({
      statusCode: 400,
      message: 'Filename is required'
    })
  }

  const data = readJobFile(filename)

  return {
    jobs: data.jobs,
    lastUpdated: new Date(data.metadata.scrape_date)
  }
})
