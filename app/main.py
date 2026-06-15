import asyncio
import logging
from app.database_supabase import get_supabase_client
from app.scraper import get_all_jobs
from app.filters import is_geographically_eligible, get_tech_stack_info, validate_job_role
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def run_pipeline():
    logger.info("Starting job collection pipeline (Supabase Cloud)...")
    supabase = get_supabase_client()

    try:
        raw_jobs = await get_all_jobs()
        logger.info(f"Scraped {len(raw_jobs)} total raw jobs.")

        approved_jobs_data = []
        for raw_job in raw_jobs:
            # 1. Validate Job Role
            if not validate_job_role(raw_job['title']):
                continue

            # 2. Check Geographic Eligibility
            if 'description' not in raw_job or not raw_job['description']:
                continue

            is_eligible, phrase = is_geographically_eligible(raw_job['description'])
            if not is_eligible:
                continue

            # 3. Extract Tech Stack
            tech_stack = get_tech_stack_info(raw_job['description'])

            # 4. Prepare data for Supabase
            job_data = {
                'company_name': raw_job['company'],
                'job_title': raw_job['title'],
                'direct_link': raw_job['url'],
                'main_tech_stack': tech_stack,
                'eligibility_phrase': phrase,
                'description': raw_job['description']
            }
            approved_jobs_data.append(job_data)

        # Upsert into Supabase (using direct_link as a unique constraint if configured)
        if approved_jobs_data:
            # Note: For real world, we should set direct_link as UNIQUE in Supabase
            # and use .upsert(). Here we just insert.
            try:
                res = supabase.table("jobs").upsert(approved_jobs_data, on_conflict="direct_link").execute()
                logger.info(f"Pipeline finished. {len(approved_jobs_data)} jobs processed for cloud storage.")
            except Exception as e:
                logger.error(f"Error pushing to Supabase: {e}")
        else:
            logger.info("No approved jobs found in this run.")

    except Exception as e:
        logger.error(f"Error in pipeline: {e}")

async def main():
    # Run once immediately
    await run_pipeline()

    # Then run periodically (e.g., every 6 hours)
    while True:
        logger.info("Waiting for next run...")
        await asyncio.sleep(6 * 3600)
        await run_pipeline()

if __name__ == "__main__":
    asyncio.run(main())
