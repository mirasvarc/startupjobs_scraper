import { defineEventHandler, getQuery } from 'h3'
import { readLatestJobFile } from '../utils/jobsData'

export default defineEventHandler(async (event) => {
  const data = readLatestJobFile()

  const searchQuery = getQuery(event).q as string | undefined
  let jobs = data.jobs

  if (searchQuery) {
    const searchLower = searchQuery.toLowerCase()
    jobs = jobs.filter((job: any) =>
      job.title.toLowerCase().includes(searchLower) ||
      job.company.toLowerCase().includes(searchLower) ||
      job.skills.key_skills.some((skill: string) => skill.toLowerCase().includes(searchLower)) ||
      job.skills.other_skills.some((skill: string) => skill.toLowerCase().includes(searchLower))
    )
  }

  return {
    jobs,
    lastUpdated: new Date(data.metadata.scrape_date)
  }
})
