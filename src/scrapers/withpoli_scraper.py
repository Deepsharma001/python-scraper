"""WithPoli job scraper implementation"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException, TimeoutException, ElementClickInterceptedException
)
from typing import List, Dict, Any
import time

from .base_scraper import BaseScraper
from .withpoli_parser import WithPoliParser
from ..utils.driver_manager import DriverManager
from ..utils.logger import get_logger
import config

logger = get_logger(__name__)


class WithPoliScraper(BaseScraper):
    """Scraper for WithPoli job listings"""
    
    def __init__(self, email: str = None, password: str = None, headless: bool = None):
        """
        Initialize WithPoli scraper
        
        Args:
            email: Login email (defaults to config)
            password: Login password (defaults to config)
            headless: Run browser in headless mode (defaults to config)
        """
        self.email = email or config.WITHPOLI_EMAIL
        self.password = password or config.WITHPOLI_PASSWORD
        self.headless = headless if headless is not None else config.SCRAPER_HEADLESS
        
        self.driver_manager = DriverManager(headless=self.headless)
        self.driver = None
        self.wait = None
        self.parser = WithPoliParser()
        
        logger.info(f"Initialized WithPoli scraper for {self.email}")
    
    def _setup(self):
        """Setup driver and wait"""
        if self.driver is None:
            self.driver = self.driver_manager.setup_driver()
            self.wait = self.driver_manager.get_wait()
    
    def login(self) -> bool:
        """Login to WithPoli"""
        self._setup()
        
        try:
            logger.info("Navigating to WithPoli login page...")
            self.driver.get(config.WITHPOLI_LOGIN_URL)
            time.sleep(5)
            
            logger.info("Entering credentials...")
            
            # Email field
            email_input = self.wait.until(
                EC.presence_of_element_located((By.ID, "emailAddress"))
            )
            email_input.clear()
            email_input.send_keys(self.email)
            time.sleep(1)
            
            # Password field
            password_input = self.driver.find_element(By.NAME, "password")
            password_input.clear()
            password_input.send_keys(self.password)
            time.sleep(1)
            
            # Submit button
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            
            # Scroll and click
            self.driver.execute_script(
                "arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});",
                login_button
            )
            time.sleep(1)
            
            try:
                login_button.click()
            except ElementClickInterceptedException:
                logger.warning("Click intercepted, using JavaScript click...")
                self.driver.execute_script("arguments[0].click();", login_button)
            
            logger.info("Waiting for login to complete...")
            time.sleep(5)
            
            # Check if login successful
            current_url = self.driver.current_url
            if 'sign-in' not in current_url.lower() and 'login' not in current_url.lower():
                logger.info("Login successful!")
                return True
            else:
                logger.error("Login failed - still on login page")
                return False
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return False
    
    def _navigate_to_jobs(self) -> bool:
        """Navigate to jobs page"""
        try:
            logger.info("Navigating to jobs page...")
            self.driver.get(config.WITHPOLI_JOBS_URL)
            time.sleep(5)
            logger.info("Jobs page loaded")
            return True
        except Exception as e:
            logger.error(f"Error navigating to jobs: {str(e)}")
            return False
    
    def _get_job_containers(self):
        """Get all job card containers"""
        try:
            time.sleep(3)
            containers = self.driver.find_elements(By.CSS_SELECTOR, "div.page_outerContainer__XZj9o")
            
            # If not found, try saving page for debugging
            if not containers:
                logger.warning("No containers found with primary selector, trying alternatives...")
                with open('data/page_debug.html', 'w', encoding='utf-8') as f:
                    f.write(self.driver.page_source)
                logger.info("Page source saved to data/page_debug.html")
                
                # Try alternative selectors
                alt_selectors = [
                    "div[class*='outerContainer']",
                    "div[class*='jobCard']",
                    "div[class*='job-card']",
                    "article",
                    "div[class*='listItem']"
                ]
                
                for selector in alt_selectors:
                    try:
                        containers = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if containers:
                            logger.info(f"Found {len(containers)} containers with selector: {selector}")
                            break
                    except:
                        continue
            
            return containers
        except Exception as e:
            logger.error(f"Error finding job containers: {str(e)}")
            return []
    
    def _click_job_card(self, container, index: int) -> bool:
        """Click a job card to open details"""
        try:
            # Try clicking the title first
            title_element = container.find_element(By.CSS_SELECTOR, "h1.page_title__4PcDd")
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});",
                title_element
            )
            time.sleep(1)
            self.driver.execute_script("arguments[0].click();", title_element)
            time.sleep(3)
            return True
        except Exception as e:
            logger.warning(f"Failed to click job card {index}: {str(e)}")
            # Fallback: try clicking container
            try:
                self.driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center'});",
                    container
                )
                time.sleep(1)
                self.driver.execute_script("arguments[0].click();", container)
                time.sleep(3)
                return True
            except:
                return False
    
    def scrape(self, max_items: int = 20) -> List[Dict[str, Any]]:
        """
        Scrape jobs from WithPoli
        
        Args:
            max_items: Maximum number of jobs to scrape (default: 20)
            
        Returns:
            List of job data dictionaries
        """
        if max_items is None:
            max_items = config.DEFAULT_MAX_JOBS
        
        logger.info(f"Starting scrape for {max_items} jobs...")
        
        # Login
        if not self.login():
            logger.error("Login failed, cannot continue")
            return []
        
        # Navigate to jobs
        if not self._navigate_to_jobs():
            logger.error("Failed to navigate to jobs page")
            return []
        
        # Get job containers
        job_containers = self._get_job_containers()
        if not job_containers:
            logger.warning("No job cards found")
            return []
        
        num_jobs = min(len(job_containers), max_items)
        logger.info(f"Found {len(job_containers)} job cards, scraping {num_jobs}")
        
        job_data_list = []
        
        for index in range(num_jobs):
            try:
                logger.info(f"\n--- Scraping Job {index + 1}/{num_jobs} ---")
                
                # Re-find containers (DOM may refresh)
                time.sleep(2)
                job_containers = self._get_job_containers()
                
                if not job_containers or index >= len(job_containers):
                    logger.warning(f"Cannot find job card at index {index}, refreshing...")
                    self.driver.get(config.WITHPOLI_JOBS_URL)
                    time.sleep(4)
                    job_containers = self._get_job_containers()
                    
                    if not job_containers or index >= len(job_containers):
                        logger.error(f"Still cannot find job cards, skipping...")
                        break
                
                container = job_containers[index]
                
                # Extract basic data from card
                card_data = self.parser.parse_job_card(container, index)
                if not card_data.get('job_title') or card_data['job_title'] == 'N/A':
                    logger.warning(f"Failed to extract card data, skipping...")
                    continue
                
                logger.info(f"Processing: {card_data['job_title']}")
                
                # Click to open details
                if not self._click_job_card(container, index):
                    logger.warning("Failed to click job card, using card data only")
                    job_data_list.append(card_data)
                    continue
                
                # Verify we're on job detail page
                current_url = self.driver.current_url
                if "/jobs" not in current_url:
                    logger.warning(f"Not on expected page: {current_url}")
                    self.driver.get(config.WITHPOLI_JOBS_URL)
                    time.sleep(3)
                    continue
                
                # Extract detailed data
                detailed_data = self.parser.parse_job_details(self.driver, card_data)
                
                # If we have an apply link, visit SmartRecruiters for complete data
                apply_link = detailed_data.get('apply_link')
                if apply_link and apply_link != 'N/A' and 'smartrecruiters.com' in apply_link:
                    logger.info("  Opening SmartRecruiters page for complete data...")
                    original_window = self.driver.current_window_handle
                    
                    try:
                        # Open apply link in new tab
                        self.driver.execute_script("window.open(arguments[0], '_blank');", apply_link)
                        time.sleep(3)
                        
                        # Switch to new tab
                        windows = self.driver.window_handles
                        self.driver.switch_to.window(windows[-1])
                        time.sleep(3)
                        
                        # Extract complete job data from SmartRecruiters
                        sr_data = self.parser.parse_smartrecruiters_data(self.driver)
                        
                        # Merge SmartRecruiters data with job_data
                        if sr_data:
                            for key, value in sr_data.items():
                                if value and value != "N/A":
                                    detailed_data[key] = value
                            logger.info("  ✅ SmartRecruiters data merged")
                        
                        # Close the tab and switch back
                        self.driver.close()
                        self.driver.switch_to.window(original_window)
                        time.sleep(1)
                        
                    except Exception as e:
                        logger.error(f"  Error extracting SmartRecruiters data: {str(e)}")
                        # Make sure we switch back to original window
                        try:
                            self.driver.switch_to.window(original_window)
                        except:
                            pass
                
                if detailed_data:
                    job_data_list.append(detailed_data)
                    logger.info(f"✅ Extracted: {detailed_data['job_title']}")
                
                # Navigate back to jobs listing
                logger.info("Returning to jobs list...")
                self.driver.get(config.WITHPOLI_JOBS_URL)
                time.sleep(4)
                
            except Exception as e:
                logger.error(f"Error processing job {index + 1}: {str(e)}")
                # Try to get back to jobs page
                try:
                    self.driver.get(config.WITHPOLI_JOBS_URL)
                    time.sleep(4)
                except:
                    pass
                continue
        
        logger.info(f"\n✅ Scraping complete! Total jobs scraped: {len(job_data_list)}")
        return job_data_list
    
    def cleanup(self):
        """Cleanup resources"""
        if self.driver_manager:
            self.driver_manager.quit()
            logger.info("Scraper cleanup complete")
