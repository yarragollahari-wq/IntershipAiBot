import requests
from bs4 import BeautifulSoup
import time
import json
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright
import re
from datetime import datetime, timedelta
import os
from fake_useragent import UserAgent
import random
from .job_cache import JobCache

class JobScraper:
    def __init__(self):
        """Initialize the job scraper with browser automation."""
        self.ua = UserAgent()
        self.job_cache = JobCache()
        self.session = requests.Session()
        self.session.headers.update(self.get_random_headers())
        
    def get_random_headers(self):
        return {
            "User-Agent": self.ua.random,
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive"
        }

    def human_delay(self, min_sec=7, max_sec=15):
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)

    def handle_captcha(self, page):
        captcha_selectors = ['.captcha', '#captcha', '[data-testid="captcha"]', 'iframe[src*="captcha"]']
        for selector in captcha_selectors:
            if page.query_selector(selector):
                print("⚠️ CAPTCHA detected! Pausing for manual intervention...")
                page.wait_for_timeout(60000)  # Wait 60 seconds
                return True
        return False

    def wait_for_content(self, page, timeout: int = 15000):
        """Wait for page content to load with better error handling."""
        try:
            # Set default navigation timeout
            page.set_default_navigation_timeout(timeout)
            
            # Wait for page to be ready
            page.wait_for_load_state('networkidle', timeout=timeout)
            
            # Wait for body content
            page.wait_for_selector('body', timeout=timeout)
            
            # Additional wait for dynamic content
            time.sleep(2)
            
        except Exception as e:
            print(f"⚠️ Timeout waiting for content: {e}")
    
    def debug_page_content(self, page, platform: str):
        """Debug page content for troubleshooting."""
        try:
            print(f"🔍 Debugging {platform} page content...")
            
            # Get page title
            title = page.title()
            print(f"📄 Page title: {title}")
            
            # Check for common elements
            body = page.query_selector('body')
            if body:
                body_text = body.inner_text()[:500]  # First 500 chars
                print(f"📝 Body content preview: {body_text}...")
            
            # Check for frames
            frames = page.frames
            print(f"🖼️ Number of frames: {len(frames)}")
            
            # Check for common job-related elements
            job_elements = page.query_selector_all('[class*="job"], [class*="internship"], [data-testid*="job"]')
            print(f"💼 Found {len(job_elements)} potential job elements")
            
        except Exception as e:
            print(f"❌ Error debugging page: {e}")
    
    def filter_jobs(self, jobs, keywords, resume_embedding, ai_agents):
        filtered = []
        for job in jobs:
            job_id = job.get('id') or job.get('link') or job.get('title')
            if self.job_cache.exists(job_id):
                continue
            if any(kw.lower() in job['title'].lower() for kw in keywords):
                filtered.append(job)
            else:
                job_emb = ai_agents.generate_embeddings_with_cohere([job['description']])[0]
                sim = ai_agents.calculate_similarity_score(resume_embedding, job_emb)
                if sim > 0.8:
                    filtered.append(job)
        return filtered

    def scrape_linkedin_internships(self, keywords: List[str] = None, location: str = "Remote") -> List[Dict]:
        """Scrape internships from LinkedIn with improved selectors and error handling."""
        if keywords is None:
            keywords = ["internship", "software", "data", "engineering", "development"]
        
        internships = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Set user agent and timeout
                page.set_extra_http_headers({
                    'User-Agent': self.ua.random
                })
                page.set_default_navigation_timeout(15000)
                
                for keyword in keywords:
                    try:
                        # LinkedIn internship search URL with more general terms
                        search_url = f"https://www.linkedin.com/jobs/search/?keywords={keyword}&location={location}&f_E=1&f_JT=I&position=1&pageNum=0"
                        
                        print(f"🔍 Searching LinkedIn for: {keyword}")
                        page.goto(search_url)
                        
                        # Wait for content to load
                        self.wait_for_content(page)
                        
                        # Handle CAPTCHA if present
                        if self.handle_captcha(page):
                            print("CAPTCHA handled, continuing...")
                        
                        # Debug page content if no jobs found
                        if not page.query_selector_all('.job-search-card, .job-card-container, [data-testid="job-card"]'):
                            self.debug_page_content(page, "LinkedIn")
                        
                        # Scroll to load more jobs
                        for _ in range(3):
                            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                            time.sleep(random.uniform(2, 4))
                        
                        # Try multiple selectors for job cards with waiting
                        job_card_selectors = [
                            '.job-search-card',
                            '.job-card-container',
                            '[data-testid="job-card"]',
                            '.job-card',
                            '.job-search-card__container'
                        ]
                        
                        job_cards = []
                        for selector in job_card_selectors:
                            try:
                                # Wait for selector with timeout
                                page.wait_for_selector(selector, timeout=5000)
                                job_cards = page.query_selector_all(selector)
                                if job_cards:
                                    print(f"✅ Found {len(job_cards)} jobs with selector: {selector}")
                                    break
                            except Exception as e:
                                print(f"⚠️ Selector {selector} not found: {e}")
                                continue
                        
                        if not job_cards:
                            # Try alternative approach
                            try:
                                job_cards = page.query_selector_all('li')
                                job_cards = [card for card in job_cards if card.query_selector('a[href*="/jobs/"]')]
                                print(f"✅ Found {len(job_cards)} jobs with alternative approach")
                            except Exception as e:
                                print(f"⚠️ Alternative approach failed: {e}")
                                continue
                        
                        for card in job_cards[:10]:  # Limit to 10 jobs per keyword
                            try:
                                # Extract job information with multiple selector attempts
                                title = ""
                                company = ""
                                location = ""
                                job_link = ""
                                
                                # Try multiple selectors for title
                                title_selectors = [
                                    '.job-search-card__title',
                                    '.job-card-list__title',
                                    '[data-testid="job-title"]',
                                    'h3',
                                    'h4',
                                    '.job-title'
                                ]
                                
                                for selector in title_selectors:
                                    try:
                                        title_elem = card.query_selector(selector)
                                        if title_elem:
                                            title = title_elem.inner_text().strip()
                                            break
                                    except Exception:
                                        continue
                                
                                # Try multiple selectors for company
                                company_selectors = [
                                    '.job-search-card__subtitle',
                                    '.job-card-list__company',
                                    '[data-testid="company-name"]',
                                    '.company-name'
                                ]
                                
                                for selector in company_selectors:
                                    try:
                                        company_elem = card.query_selector(selector)
                                        if company_elem:
                                            company = company_elem.inner_text().strip()
                                            break
                                    except Exception:
                                        continue
                                
                                # Try multiple selectors for location
                                location_selectors = [
                                    '.job-search-card__location',
                                    '.job-card-list__location',
                                    '[data-testid="job-location"]',
                                    '.job-location'
                                ]
                                
                                for selector in location_selectors:
                                    try:
                                        location_elem = card.query_selector(selector)
                                        if location_elem:
                                            location = location_elem.inner_text().strip()
                                            break
                                    except Exception:
                                        continue
                                
                                # Get job link
                                try:
                                    link_elem = card.query_selector('a[href*="/jobs/"]')
                                    if link_elem:
                                        job_link = link_elem.get_attribute('href')
                                        if job_link and not job_link.startswith('http'):
                                            job_link = "https://www.linkedin.com" + job_link
                                except Exception:
                                    pass
                                
                                if title and company:
                                    internship = {
                                        'title': title,
                                        'company': company,
                                        'location': location,
                                        'link': job_link,
                                        'platform': 'LinkedIn',
                                        'keywords': keyword,
                                        'scraped_at': datetime.now().isoformat()
                                    }
                                    
                                    # Get detailed job description if link is available
                                    if job_link:
                                        try:
                                            internship['description'] = self._get_linkedin_job_description(page, job_link)
                                        except Exception as e:
                                            print(f"⚠️ Error getting description: {e}")
                                            internship['description'] = ""
                                    
                                    internships.append(internship)
                                    print(f"✅ Found: {title} at {company}")
                                
                            except Exception as e:
                                print(f"⚠️ Error extracting LinkedIn job: {e}")
                                continue
                        
                        # Add delay between keywords
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as e:
                        print(f"⚠️ Error searching LinkedIn for {keyword}: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            print(f"❌ Error scraping LinkedIn: {e}")
        
        return internships
    
    def _get_linkedin_job_description(self, page, job_url: str) -> str:
        """Get detailed job description from LinkedIn job page."""
        try:
            page.goto(job_url)
            self.wait_for_content(page)
            
            # Handle CAPTCHA if present
            if self.handle_captcha(page):
                print("CAPTCHA handled on job page...")
            
            # Try multiple selectors for description
            description_selectors = [
                '.description__text',
                '.job-description',
                '[data-testid="job-description"]',
                '.show-more-less-html__markup',
                '.job-description__content'
            ]
            
            for selector in description_selectors:
                try:
                    page.wait_for_selector(selector, timeout=5000)
                    description_elem = page.query_selector(selector)
                    if description_elem:
                        return description_elem.inner_text().strip()
                except Exception:
                    continue
            
        except Exception as e:
            print(f"Error getting LinkedIn job description: {e}")
        
        return ""
    
    def scrape_internshala_internships(self, keywords: List[str] = None, ai_agents=None, resume_embedding=None) -> List[Dict]:
        """Scrape internships from Internshala with improved selectors and error handling."""
        if keywords is None:
            keywords = ["internship", "software", "data", "engineering", "development"]
        internships = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_extra_http_headers(self.get_random_headers())
            for keyword in keywords:
                search_url = f"https://internshala.com/internships/{keyword.replace(' ', '-')}-internship"
                print(f"🔍 Searching Internshala for: {keyword}")
                page.goto(search_url)
                page.wait_for_load_state('networkidle')
                self.human_delay()
                if self.handle_captcha(page):
                    print("CAPTCHA handled, continuing...")
                job_cards = page.query_selector_all('.internship_meta')
                jobs = []
                for card in job_cards:
                    title_elem = card.query_selector('.profile')
                    company_elem = card.query_selector('.company_name')
                    link_elem = card.query_selector('a[href*="/internship/"]')
                    job_id = link_elem.get_attribute('href') if link_elem else None
                    if not job_id or self.job_cache.exists(job_id):
                        continue
                    title = title_elem.inner_text().strip() if title_elem else ""
                    company = company_elem.inner_text().strip() if company_elem else ""
                    job_link = f"https://internshala.com{job_id}" if job_id else ""
                    jobs.append({
                        'id': job_id,
                        'title': title,
                        'company': company,
                        'link': job_link,
                        'description': '',  # Will be filled after filtering
                        'platform': 'Internshala',
                        'scraped_at': datetime.now().isoformat()
                    })
                # Pre-filter jobs
                filtered_jobs = self.filter_jobs(jobs, keywords, resume_embedding, ai_agents)
                for job in filtered_jobs:
                    # Visit job detail page only for filtered jobs
                    page.goto(job['link'])
                    page.wait_for_load_state('networkidle')
                    self.human_delay()
                    if self.handle_captcha(page):
                        print("CAPTCHA handled, continuing...")
                    desc_elem = page.query_selector('.internship_details_container')
                    job['description'] = desc_elem.inner_text().strip() if desc_elem else ""
                    self.job_cache.add(job['id'])
                    internships.append(job)
                    print(f"✅ Scraped: {job['title']} at {job['company']}")
            browser.close()
        return internships
    
    def _get_internshala_job_description(self, page, job_url: str) -> str:
        """Get detailed job description from Internshala job page."""
        try:
            page.goto(job_url)
            self.wait_for_content(page)
            
            # Handle CAPTCHA if present
            if self.handle_captcha(page):
                print("CAPTCHA handled on job page...")
            
            # Try multiple selectors for description
            description_selectors = [
                '.internship_details_container',
                '.job-description',
                '[data-testid="job-description"]',
                '.internship-details'
            ]
            
            for selector in description_selectors:
                try:
                    page.wait_for_selector(selector, timeout=5000)
                    description_elem = page.query_selector(selector)
                    if description_elem:
                        return description_elem.inner_text().strip()
                except Exception:
                    continue
            
        except Exception as e:
            print(f"Error getting Internshala job description: {e}")
        
        return ""
    
    def scrape_angel_list_internships(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape internships from AngelList (Wellfound) with improved selectors."""
        if keywords is None:
            keywords = ["internship", "software", "data", "engineering", "development"]
        
        internships = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Set user agent
                page.set_extra_http_headers({
                    'User-Agent': self.ua.random
                })
                
                for keyword in keywords:
                    try:
                        # AngelList search URL
                        search_url = f"https://wellfound.com/jobs?keywords={keyword}&job_types=internship"
                        
                        print(f"🔍 Searching AngelList for: {keyword}")
                        page.goto(search_url)
                        page.wait_for_load_state('networkidle')
                        
                        # Handle CAPTCHA if present
                        if self.handle_captcha(page):
                            print("CAPTCHA handled, continuing...")
                        
                        # Try multiple selectors for job cards
                        job_card_selectors = [
                            '[data-testid="job-card"]',
                            '.job-card',
                            '.job-listing',
                            '[class*="job-card"]'
                        ]
                        
                        job_cards = []
                        for selector in job_card_selectors:
                            job_cards = page.query_selector_all(selector)
                            if job_cards:
                                print(f"✅ Found {len(job_cards)} jobs with selector: {selector}")
                                break
                        
                        if not job_cards:
                            # Try alternative approach
                            job_cards = page.query_selector_all('[class*="job"]')
                            print(f"✅ Found {len(job_cards)} jobs with alternative approach")
                        
                        for card in job_cards[:10]:  # Limit to 10 jobs per keyword
                            try:
                                # Extract job information with multiple selector attempts
                                title = ""
                                company = ""
                                location = ""
                                job_link = ""
                                
                                # Try multiple selectors for title
                                title_selectors = [
                                    '[data-testid="job-title"]',
                                    '.job-title',
                                    'h3',
                                    'h4'
                                ]
                                
                                for selector in title_selectors:
                                    title_elem = card.query_selector(selector)
                                    if title_elem:
                                        title = title_elem.inner_text().strip()
                                        break
                                
                                # Try multiple selectors for company
                                company_selectors = [
                                    '[data-testid="company-name"]',
                                    '.company-name',
                                    '.company'
                                ]
                                
                                for selector in company_selectors:
                                    company_elem = card.query_selector(selector)
                                    if company_elem:
                                        company = company_elem.inner_text().strip()
                                        break
                                
                                # Try multiple selectors for location
                                location_selectors = [
                                    '[data-testid="job-location"]',
                                    '.job-location',
                                    '.location'
                                ]
                                
                                for selector in location_selectors:
                                    location_elem = card.query_selector(selector)
                                    if location_elem:
                                        location = location_elem.inner_text().strip()
                                        break
                                
                                # Get job link
                                link_elem = card.query_selector('a[href*="/jobs/"]')
                                if link_elem:
                                    job_link = link_elem.get_attribute('href')
                                    if job_link and not job_link.startswith('http'):
                                        job_link = "https://wellfound.com" + job_link
                                
                                if title and company:
                                    internship = {
                                        'title': title,
                                        'company': company,
                                        'location': location,
                                        'link': job_link,
                                        'platform': 'AngelList',
                                        'keywords': keyword,
                                        'scraped_at': datetime.now().isoformat()
                                    }
                                    
                                    internships.append(internship)
                                    print(f"✅ Found: {title} at {company}")
                                
                            except Exception as e:
                                print(f"⚠️ Error extracting AngelList job: {e}")
                                continue
                        
                        # Add delay between keywords
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as e:
                        print(f"⚠️ Error searching AngelList for {keyword}: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            print(f"❌ Error scraping AngelList: {e}")
        
        return internships
    
    def scrape_indeed_internships(self, keywords: List[str] = None, location: str = "Remote") -> List[Dict]:
        """Scrape internships from Indeed with improved selectors and error handling."""
        if keywords is None:
            keywords = ["internship", "software", "data", "engineering", "development"]
        
        internships = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Set user agent and timeout
                page.set_extra_http_headers({
                    'User-Agent': self.ua.random
                })
                page.set_default_navigation_timeout(15000)
                
                for keyword in keywords:
                    try:
                        # Indeed search URL
                        search_url = f"https://in.indeed.com/jobs?q={keyword}&l={location}&jt=internship"
                        
                        print(f"🔍 Searching Indeed for: {keyword}")
                        page.goto(search_url)
                        
                        # Wait for content to load
                        self.wait_for_content(page)
                        
                        # Handle CAPTCHA if present
                        if self.handle_captcha(page):
                            print("CAPTCHA handled, continuing...")
                        
                        # Debug page content if no jobs found
                        if not page.query_selector_all('[data-testid="job-card"], .job_seen_beacon, .jobsearch-ResultsList li'):
                            self.debug_page_content(page, "Indeed")
                        
                        # Try multiple selectors for job cards with waiting
                        job_card_selectors = [
                            '[data-testid="job-card"]',
                            '.job_seen_beacon',
                            '.jobsearch-ResultsList li',
                            '[class*="job"]',
                            '.job_seen_beacon'
                        ]
                        
                        job_cards = []
                        for selector in job_card_selectors:
                            try:
                                # Wait for selector with timeout
                                page.wait_for_selector(selector, timeout=5000)
                                job_cards = page.query_selector_all(selector)
                                if job_cards:
                                    print(f"✅ Found {len(job_cards)} jobs with selector: {selector}")
                                    break
                            except Exception as e:
                                print(f"⚠️ Selector {selector} not found: {e}")
                                continue
                        
                        if not job_cards:
                            # Try alternative approach
                            try:
                                job_cards = page.query_selector_all('[class*="job"]')
                                print(f"✅ Found {len(job_cards)} jobs with alternative approach")
                            except Exception as e:
                                print(f"⚠️ Alternative approach failed: {e}")
                                continue
                        
                        for card in job_cards[:10]:  # Limit to 10 jobs per keyword
                            try:
                                # Extract job information with multiple selector attempts
                                title = ""
                                company = ""
                                location = ""
                                job_link = ""
                                
                                # Try multiple selectors for title
                                title_selectors = [
                                    '[data-testid="job-title"]',
                                    '.jobTitle',
                                    'h2',
                                    'h3',
                                    '[class*="title"]'
                                ]
                                
                                for selector in title_selectors:
                                    try:
                                        title_elem = card.query_selector(selector)
                                        if title_elem:
                                            title = title_elem.inner_text().strip()
                                            break
                                    except Exception:
                                        continue
                                
                                # Try multiple selectors for company
                                company_selectors = [
                                    '[data-testid="company-name"]',
                                    '.companyName',
                                    '.company',
                                    '[class*="company"]'
                                ]
                                
                                for selector in company_selectors:
                                    try:
                                        company_elem = card.query_selector(selector)
                                        if company_elem:
                                            company = company_elem.inner_text().strip()
                                            break
                                    except Exception:
                                        continue
                                
                                # Try multiple selectors for location
                                location_selectors = [
                                    '[data-testid="job-location"]',
                                    '.companyLocation',
                                    '.location',
                                    '[class*="location"]'
                                ]
                                
                                for selector in location_selectors:
                                    try:
                                        location_elem = card.query_selector(selector)
                                        if location_elem:
                                            location = location_elem.inner_text().strip()
                                            break
                                    except Exception:
                                        continue
                                
                                # Get job link
                                try:
                                    link_elem = card.query_selector('a[href*="/viewjob"]')
                                    if link_elem:
                                        job_link = link_elem.get_attribute('href')
                                        if job_link and not job_link.startswith('http'):
                                            job_link = "https://in.indeed.com" + job_link
                                except Exception:
                                    pass
                                
                                if title and company:
                                    internship = {
                                        'title': title,
                                        'company': company,
                                        'location': location,
                                        'link': job_link,
                                        'platform': 'Indeed',
                                        'keywords': keyword,
                                        'scraped_at': datetime.now().isoformat()
                                    }
                                    
                                    # Get detailed job description if link is available
                                    if job_link:
                                        try:
                                            internship['description'] = self._get_indeed_job_description(page, job_link)
                                        except Exception as e:
                                            print(f"⚠️ Error getting description: {e}")
                                            internship['description'] = ""
                                    
                                    internships.append(internship)
                                    print(f"✅ Found: {title} at {company}")
                                
                            except Exception as e:
                                print(f"⚠️ Error extracting Indeed job: {e}")
                                continue
                        
                        # Add delay between keywords
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as e:
                        print(f"⚠️ Error searching Indeed for {keyword}: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            print(f"❌ Error scraping Indeed: {e}")
        
        return internships
    
    def _get_indeed_job_description(self, page, job_url: str) -> str:
        """Get detailed job description from Indeed job page."""
        try:
            page.goto(job_url)
            self.wait_for_content(page)
            
            # Handle CAPTCHA if present
            if self.handle_captcha(page):
                print("CAPTCHA handled on job page...")
            
            # Try multiple selectors for description
            description_selectors = [
                '[data-testid="job-description"]',
                '.job-description',
                '#jobDescriptionText',
                '.jobsearch-jobDescriptionText',
                '[class*="description"]'
            ]
            
            for selector in description_selectors:
                try:
                    page.wait_for_selector(selector, timeout=5000)
                    description_elem = page.query_selector(selector)
                    if description_elem:
                        return description_elem.inner_text().strip()
                except Exception:
                    continue
            
        except Exception as e:
            print(f"Error getting Indeed job description: {e}")
        
        return ""
    
    def scrape_all_platforms(self, keywords: List[str] = None, location: str = "Remote") -> List[Dict]:
        """Scrape internships from all platforms with improved error handling."""
        all_internships = []
        
        # Use more general keywords if none provided
        if keywords is None:
            keywords = [
                "internship", "software", "data", "engineering", "development",
                "python", "javascript", "react", "node", "machine learning",
                "frontend", "backend", "full stack", "web development", "programming",
                "computer science", "information technology", "software engineering",
                "data science", "artificial intelligence", "mobile development",
                "cloud computing", "cybersecurity", "database", "devops"
            ]
        
        print(f"🔍 Starting internship search with keywords: {keywords}")
        
        # Scrape LinkedIn
        print("\n📊 Scraping LinkedIn internships...")
        linkedin_internships = self.scrape_linkedin_internships(keywords, location)
        all_internships.extend(linkedin_internships)
        print(f"✅ Found {len(linkedin_internships)} LinkedIn internships")
        
        # Scrape Internshala
        print("\n📊 Scraping Internshala internships...")
        internshala_internships = self.scrape_internshala_internships(keywords)
        all_internships.extend(internshala_internships)
        print(f"✅ Found {len(internshala_internships)} Internshala internships")
        
        # Scrape AngelList
        print("\n📊 Scraping AngelList internships...")
        angellist_internships = self.scrape_angel_list_internships(keywords)
        all_internships.extend(angellist_internships)
        print(f"✅ Found {len(angellist_internships)} AngelList internships")
        
        # Scrape Indeed
        print("\n📊 Scraping Indeed internships...")
        indeed_internships = self.scrape_indeed_internships(keywords, location)
        all_internships.extend(indeed_internships)
        print(f"✅ Found {len(indeed_internships)} Indeed internships")
        
        # Remove duplicates based on title and company
        unique_internships = []
        seen = set()
        
        for internship in all_internships:
            key = f"{internship['title']}_{internship['company']}"
            if key not in seen:
                seen.add(key)
                unique_internships.append(internship)
        
        print(f"\n🎯 Total unique internships found: {len(unique_internships)}")
        return unique_internships
    
    def save_internships_to_json(self, internships: List[Dict], filename: str = "scraped_internships.json"):
        """Save scraped internships to JSON file."""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(internships, f, indent=2, ensure_ascii=False)
            print(f"💾 Saved {len(internships)} internships to {filename}")
        except Exception as e:
            print(f"❌ Error saving internships: {e}")
    
    def load_internships_from_json(self, filename: str = "scraped_internships.json") -> List[Dict]:
        """Load internships from JSON file."""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️ File {filename} not found")
            return []
        except Exception as e:
            print(f"❌ Error loading internships: {e}")
            return [] 