import { defineEventHandler } from 'h3'
import { listJobFiles } from '../utils/jobsData'

export default defineEventHandler(() => listJobFiles())
