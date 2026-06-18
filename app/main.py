import asyncio
import logging
from app.database_supabase import get_supabase_client
from app.scraper import get_all_jobs
from app.filters import validate_de_role, validate_worldwide_eligibility, get_tech_stack_info
from datetime import datetime, timezone
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def run_ingestion():
    logger.info("CRITICAL: Starting ingestion execution...")
    supabase = get_supabase_client()

    stats = {
        'FOUND': 0,
        'ACCEPTED': 0,
        'REJECTED_ROLE': 0,
        'REJECTED_GEO': 0,
        'INVALID': 0,
        'DUPLICATE': 0,
        'SOURCES': {'WWR': 0, 'RemoteOK': 0}
    }

    rejection_reasons = []

    try:
        raw_jobs = await get_all_jobs()
        stats['FOUND'] = len(raw_jobs)

        to_upsert = []
        seen_links = set()

        for raw_job in raw_jobs:
            source = raw_job.get('source', 'Unknown')
            stats['SOURCES'][source] = stats['SOURCES'].get(source, 0) + 1

            if raw_job['url'] in seen_links:
                stats['DUPLICATE'] += 1
                continue
            seen_links.add(raw_job['url'])

            if not raw_job.get('description'):
                stats['INVALID'] += 1
                rejection_reasons.append(f"INVALID: No description for {raw_job['title']}")
                continue

            is_valid_role, role_reason = validate_de_role(raw_job['title'])
            if not is_valid_role:
                stats['REJECTED_ROLE'] += 1
                rejection_reasons.append(f"REJECTED_ROLE: {raw_job['title']} - {role_reason}")
                continue

            is_eligible, geo_reason = validate_worldwide_eligibility(raw_job['description'])
            if not is_eligible:
                stats['REJECTED_GEO'] += 1
                rejection_reasons.append(f"REJECTED_GEO: {raw_job['title']} - {geo_reason}")
                continue

            tech_stack = get_tech_stack_info(raw_job['description'])
            job_record = {
                'company_name': raw_job['company'],
                'job_title': raw_job['title'],
                'direct_link': raw_job['url'],
                'main_tech_stack': tech_stack,
                'eligibility_phrase': geo_reason,
                'description': raw_job['description'],
                'source_name': source,
                'external_id': str(raw_job.get('external_id')),
                'validation_reason': role_reason,
                'worldwide_reason': geo_reason,
                'status': 'ACCEPTED',
                'ingestion_timestamp': datetime.now(timezone.utc).isoformat()
            }
            to_upsert.append(job_record)
            stats['ACCEPTED'] += 1

        logger.info(f"--- INGESTION AUDIT ---")
        logger.info(f"TOTAL FOUND: {stats['FOUND']}")
        logger.info(f"ACCEPTED: {stats['ACCEPTED']}")
        logger.info(f"REJECTED (ROLE): {stats['REJECTED_ROLE']}")
        logger.info(f"REJECTED (GEO): {stats['REJECTED_GEO']}")
        logger.info(f"INVALID: {stats['INVALID']}")
        logger.info(f"DUPLICATE: {stats['DUPLICATE']}")
        logger.info(f"SOURCES: {stats['SOURCES']}")

        if rejection_reasons:
            logger.info("--- REJECTION SAMPLES ---")
            for reason in rejection_reasons[:10]:
                logger.info(reason)

        if stats['ACCEPTED'] < 30:
            logger.error(f"FATAL: Only {stats['ACCEPTED']} valid jobs found. Threshold is 30. DEPLOYMENT BLOCKED.")
        else:
            logger.info(f"SUCCESS: {stats['ACCEPTED']} jobs approved. Threshold met.")
            if to_upsert:
                supabase.table("jobs").upsert(to_upsert, on_conflict="direct_link").execute()
                logger.info(f"Database sync complete.")

    except Exception as e:
        logger.error(f"PIPELINE CRASHED: {e}")

async def main():
    while True:
        await run_ingestion()
        logger.info("Sleeping for 6 hours before next ingestion...")
        await asyncio.sleep(6 * 3600)

if __name__ == "__main__":
    asyncio.run(main())
