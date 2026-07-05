import { readFileSync, readdirSync, existsSync } from 'fs'
import { join, resolve } from 'path'
import { createError } from 'h3'

export const JOB_FILE_PATTERN = /^startup_jobs_\d{8}_\d{6}\.json$/

export interface JobData {
  metadata: {
    scrape_date: string
    total_jobs: number
    source_url: string
  }
  jobs: any[]
}

export function getDataDir(): string {
  const configured = useRuntimeConfig().dataDir
  const dir = configured
    ? resolve(configured)
    : resolve(process.cwd(), '../files')

  if (!existsSync(dir)) {
    throw createError({
      statusCode: 500,
      message: `Job data directory not found: ${dir}`
    })
  }

  return dir
}

export function listJobFiles(): string[] {
  return readdirSync(getDataDir())
    .filter((file) => JOB_FILE_PATTERN.test(file))
    .sort()
    .reverse()
}

export function readJobFile(filename: string): JobData {
  if (!JOB_FILE_PATTERN.test(filename)) {
    throw createError({
      statusCode: 400,
      message: 'Invalid job data filename'
    })
  }

  const filePath = join(getDataDir(), filename)
  if (!existsSync(filePath)) {
    throw createError({
      statusCode: 404,
      message: `Job data file not found: ${filename}`
    })
  }

  return JSON.parse(readFileSync(filePath, 'utf-8'))
}

export function readLatestJobFile(): JobData {
  const latest = listJobFiles()[0]
  if (!latest) {
    throw createError({
      statusCode: 404,
      message: 'No job data files found'
    })
  }
  return readJobFile(latest)
}
