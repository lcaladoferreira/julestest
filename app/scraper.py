import asyncio
import re
from playwright.async_api import async_playwright
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def scrape_wwr():
    """
    Scrapes We Work Remotely for all jobs to maximize candidate pool.
    """
    url = "https://weworkremotely.com/remote-jobs/search"
    jobs = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        page = await context.new_page()

        logger.info(f"Scraping WWR (Full Search): {url}")
        await page.goto(url, wait_until="domcontentloaded")

        # Scrape all jobs listed
        jobs_data = await page.evaluate("""
            () => {
                const results = [];
                const items = document.querySelectorAll('li.new-listing-container');
                items.forEach(item => {
                    const link = item.querySelector('a[href^="/remote-jobs/"]');
                    const title = item.querySelector('.title');
                    const company = item.querySelector('.company');
                    const idAttr = item.id; // Usually something like 'job-12345'

                    if (link && title && !link.href.includes('find-your-plan')) {
                        results.push({
                            title: title.innerText.trim(),
                            company: company ? company.innerText.trim() : "Unknown",
                            url: link.href,
                            external_id: idAttr || link.href.split('/').pop(),
                            source: 'WWR'
                        });
                    }
                });
                return results;
            }
        """)

        # Fetch descriptions for all
        for job in jobs_data:
            try:
                await page.goto(job['url'], wait_until="networkidle", timeout=30000)
                desc_div = await page.query_selector("#job-details") or await page.query_selector(".job-description")
                job['description'] = await desc_div.inner_text() if desc_div else ""
            except Exception as e:
                job['description'] = ""

        await browser.close()

    return jobs_data

async def scrape_remoteok():
    """
    Scrapes RemoteOK for all technical jobs.
    """
    url = "https://remoteok.com/remote-engineer-jobs"
    jobs = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        page = await context.new_page()

        logger.info(f"Scraping RemoteOK (Engineering): {url}")
        await page.goto(url, wait_until="domcontentloaded")

        # Extract from table
        jobs_data = await page.evaluate("""
            () => {
                const results = [];
                const rows = document.querySelectorAll('tr.job');
                rows.forEach(row => {
                    const title = row.querySelector('h2');
                    const company = row.querySelector('h3');
                    const link = row.querySelector('a.prevent-default');
                    const id = row.getAttribute('data-id');

                    if (title && company && link) {
                        results.push({
                            title: title.innerText.trim(),
                            company: company.innerText.trim(),
                            url: link.href,
                            external_id: id || link.href.split('/').pop(),
                            source: 'RemoteOK'
                        });
                    }
                });
                return results;
            }
        """)

        for job in jobs_data:
            try:
                await page.goto(job['url'], wait_until="networkidle", timeout=30000)
                desc_div = await page.query_selector(".description") or await page.query_selector(".job-description")
                job['description'] = await desc_div.inner_text() if desc_div else ""
            except Exception as e:
                job['description'] = ""

        await browser.close()

    return jobs_data

async def get_all_jobs():
    wwr_jobs = await scrape_wwr()
    rok_jobs = await scrape_remoteok()
    return wwr_jobs + rok_jobs
