import asyncio
import re
from playwright.async_api import async_playwright
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def scrape_wwr():
    """
    Scrapes We Work Remotely for Data-related jobs using robust JS evaluation.
    """
    url = "https://weworkremotely.com/categories/remote-data-science-jobs"
    jobs = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        page = await context.new_page()

        logger.info(f"Scraping WWR: {url}")
        await page.goto(url, wait_until="domcontentloaded")

        # Robust extraction using evaluate
        jobs = await page.evaluate("""
            () => {
                const results = [];
                // WWR often lists jobs in section.jobs li
                const items = document.querySelectorAll('section.jobs li');
                items.forEach(item => {
                    const link = item.querySelector('a[href^="/remote-jobs/"]');
                    const title = item.querySelector('.title');
                    const company = item.querySelector('.company');

                    if (link && title && !link.href.includes('find-your-plan')) {
                        results.push({
                            title: title.innerText.trim(),
                            company: company ? company.innerText.trim() : "Unknown",
                            url: link.href,
                            source: 'WWR'
                        });
                    }
                });
                return results;
            }
        """)

        logger.info(f"Extracted {len(jobs)} jobs from WWR list.")

        # Fetch descriptions
        for job in jobs[:10]: # Limit for processing efficiency in this env
            try:
                await page.goto(job['url'], wait_until="networkidle")
                desc_div = await page.query_selector("#job-details") or await page.query_selector(".job-description")
                if desc_div:
                    job['description'] = await desc_div.inner_text()
                else:
                    job['description'] = ""
            except Exception as e:
                logger.error(f"Error fetching description for {job['url']}: {e}")
                job['description'] = ""

        await browser.close()

    return jobs

async def scrape_remoteok():
    """
    Scrapes RemoteOK for Data-related jobs.
    """
    url = "https://remoteok.com/remote-data-jobs"
    jobs = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        page = await context.new_page()

        logger.info(f"Scraping RemoteOK: {url}")
        await page.goto(url, wait_until="domcontentloaded")

        # RemoteOK is a table structure
        jobs = await page.evaluate("""
            () => {
                const results = [];
                const rows = document.querySelectorAll('tr.job');
                rows.forEach(row => {
                    const title = row.querySelector('h2');
                    const company = row.querySelector('h3');
                    const link = row.querySelector('a.prevent-default');

                    if (title && company && link) {
                        results.push({
                            title: title.innerText.trim(),
                            company: company.innerText.trim(),
                            url: link.href,
                            source: 'RemoteOK'
                        });
                    }
                });
                return results;
            }
        """)

        logger.info(f"Extracted {len(jobs)} jobs from RemoteOK list.")

        for job in jobs[:10]:
            try:
                await page.goto(job['url'], wait_until="networkidle")
                desc_div = await page.query_selector(".description") or await page.query_selector(".job-description")
                if desc_div:
                    job['description'] = await desc_div.inner_text()
                else:
                    job['description'] = ""
            except Exception as e:
                logger.error(f"Error fetching description for {job['url']}: {e}")
                job['description'] = ""

        await browser.close()

    return jobs

async def get_all_jobs():
    wwr_jobs = await scrape_wwr()
    rok_jobs = await scrape_remoteok()
    return wwr_jobs + rok_jobs

if __name__ == "__main__":
    results = asyncio.run(get_all_jobs())
    print(f"Found {len(results)} jobs total.")
