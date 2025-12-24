"""Parser for WithPoli job data"""

from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from typing import Dict, Any, List
from datetime import datetime
from ..utils.logger import get_logger

logger = get_logger(__name__)


class WithPoliParser:
    """Parser for extracting job data from WithPoli pages"""
    
    @staticmethod
    def parse_job_card(container: WebElement, index: int) -> Dict[str, Any]:
        """
        Extract job data from a job card
        
        Args:
            container: WebElement containing the job card
            index: Index of the job card
            
        Returns:
            Dictionary with job data
        """
        job_data = {
            'data_source': 'WP',
            'scraped_at': datetime.now().isoformat()
        }
        
        try:
            # Extract Job Title
            try:
                title_elem = container.find_element(By.CSS_SELECTOR, "h1.page_title__4PcDd")
                job_data['job_title'] = title_elem.text.strip()
            except NoSuchElementException:
                job_data['job_title'] = 'N/A'
            
            # Extract Company Name
            try:
                company_elem = container.find_element(By.CSS_SELECTOR, "h2.page_company__pAdcl")
                job_data['company_name'] = company_elem.text.strip()
            except NoSuchElementException:
                job_data['company_name'] = 'N/A'
            
            # Extract Company Logo
            try:
                logo_elem = container.find_element(By.CSS_SELECTOR, "img.page_companyIcon__wryxA")
                srcset = logo_elem.get_attribute('srcset')
                if srcset:
                    job_data['company_logo'] = srcset.split(',')[-1].strip().split(' ')[0]
                else:
                    job_data['company_logo'] = logo_elem.get_attribute('src')
            except NoSuchElementException:
                job_data['company_logo'] = 'N/A'
            
            # Extract Job Date
            try:
                date_elem = container.find_element(By.CSS_SELECTOR, "span.page_jobDate__lgmTL")
                job_data['posted_date'] = date_elem.text.strip()
            except NoSuchElementException:
                job_data['posted_date'] = 'N/A'
            
            # Extract Key Features (Job Type, Level, Location)
            job_data.update(WithPoliParser._parse_key_features(container))
            
            # Extract Sponsorship Tags
            job_data.update(WithPoliParser._parse_sponsorship_tags(container))
            
            # Default salary
            job_data['salary'] = 'N/A'
            
            return job_data
            
        except Exception as e:
            logger.error(f"Error parsing job card {index}: {str(e)}")
            return job_data
    
    @staticmethod
    def _parse_key_features(container: WebElement) -> Dict[str, str]:
        """Parse job type, level, and location"""
        features = {
            'job_type': 'N/A',
            'job_level': 'N/A',
            'location': 'N/A'
        }
        
        try:
            features_div = container.find_element(By.CSS_SELECTOR, "div.page_keyFeatures__IpuDr")
            feature_elements = features_div.find_elements(By.TAG_NAME, "span")
            
            for i, feature in enumerate(feature_elements):
                feature_text = feature.text.strip()
                if i == 0 and ('time' in feature_text.lower() or 'contract' in feature_text.lower()):
                    features['job_type'] = feature_text
                elif i == 1 and any(level in feature_text.lower() for level in ['level', 'entry', 'senior', 'mid']):
                    features['job_level'] = feature_text
                elif i == 2:
                    features['location'] = feature_text
        except NoSuchElementException:
            pass
        
        return features
    
    @staticmethod
    def _parse_sponsorship_tags(container: WebElement) -> Dict[str, Any]:
        """Parse sponsorship and other tags"""
        tag_data = {
            'visa_sponsorship_likely': False,
            'visa_sponsorship_mentioned': False,
            'new_posting': False,
            'graduate_visa_suitable': False,
            'licensed_sponsor': False,
            'other_tags': []
        }
        
        try:
            tags_div = container.find_element(By.CSS_SELECTOR, "div.page_sponsorshipTags__fwYe0")
            tag_elements = tags_div.find_elements(By.CSS_SELECTOR, "span.page_tag__7sAaq")
            
            for tag_elem in tag_elements:
                tag_text = tag_elem.text.strip().lower()
                if not tag_text:
                    continue
                
                if 'visa sponsorship likely' in tag_text:
                    tag_data['visa_sponsorship_likely'] = True
                elif 'visa sponsorship mentioned' in tag_text:
                    tag_data['visa_sponsorship_mentioned'] = True
                elif 'new posting' in tag_text:
                    tag_data['new_posting'] = True
                elif 'graduate visa suitable' in tag_text:
                    tag_data['graduate_visa_suitable'] = True
                elif 'licensed sponsor' in tag_text:
                    tag_data['licensed_sponsor'] = True
                else:
                    tag_data['other_tags'].append(tag_text)
            
            # Convert list to comma-separated string
            tag_data['other_tags'] = ', '.join(tag_data['other_tags']) if tag_data['other_tags'] else 'N/A'
            
        except NoSuchElementException:
            tag_data['other_tags'] = 'N/A'
        
        return tag_data
    
    @staticmethod
    def parse_job_details(driver, card_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract detailed job data from job detail page
        
        Args:
            driver: Selenium WebDriver instance
            card_data: Initial data from job card
            
        Returns:
            Complete job data dictionary
        """
        job_data = card_data.copy()
        
        try:
            # Save page HTML for debugging
            try:
                with open('data/job_detail_page.html', 'w', encoding='utf-8') as f:
                    f.write(driver.page_source)
                logger.info("Saved job detail page HTML for debugging")
            except:
                pass
            
            # Extract Job Description
            try:
                desc_section = driver.find_element(By.CSS_SELECTOR, "div.jobPost_description__2W3HU")
                job_data['job_description'] = desc_section.text.strip()
                logger.info(f"Found job description: {job_data['job_description'][:100]}...")
            except NoSuchElementException:
                logger.warning("Job description not found with primary selector, trying alternatives...")
                # Try alternative selectors
                alt_selectors = [
                    "div[class*='description']",
                    "div[class*='jobPost']",
                    "div.description",
                    "section[class*='description']"
                ]
                for selector in alt_selectors:
                    try:
                        desc_section = driver.find_element(By.CSS_SELECTOR, selector)
                        job_data['job_description'] = desc_section.text.strip()
                        logger.info(f"Found description with {selector}")
                        break
                    except:
                        continue
                else:
                    job_data['job_description'] = 'N/A'
            
            # Extract Apply Link
            try:
                apply_link = driver.find_element(By.CSS_SELECTOR, "a.jobPost_applyButton__20X0v")
                job_data['apply_link'] = apply_link.get_attribute('href')
                logger.info(f"Found apply link: {job_data['apply_link']}")
            except NoSuchElementException:
                logger.warning("Apply link not found with primary selector, trying alternatives...")
                # Try alternative selectors
                alt_selectors = [
                    "a[class*='apply']",
                    "a[class*='Apply']",
                    "button[class*='apply']",
                    "a[href*='jobs.smartrecruiters.com']",
                    "a[href*='apply']",
                    "a[href*='mailto'][href*='expired']"  # Fallback: extract from mailto link
                ]
                for selector in alt_selectors:
                    try:
                        apply_elem = driver.find_element(By.CSS_SELECTOR, selector)
                        href = apply_elem.get_attribute('href')
                        if href:
                            # If it's a mailto link, extract the actual URL from it
                            if 'mailto' in href and 'expired' in href:
                                import re
                                # Extract URL from mailto body parameter
                                url_match = re.search(r'https?%3A%2F%2F[^&\s\"]+', href)
                                if url_match:
                                    # URL decode the extracted URL
                                    from urllib.parse import unquote
                                    extracted_url = unquote(url_match.group(0))
                                    job_data['apply_link'] = extracted_url
                                    logger.info(f"Extracted apply link from mailto: {extracted_url}")
                                    break
                            else:
                                job_data['apply_link'] = href
                                logger.info(f"Found apply link with {selector}: {href}")
                                break
                    except:
                        continue
                else:
                    job_data['apply_link'] = 'N/A'
            
            # Extract Company Website
            try:
                website_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='http']")
                for link in website_links:
                    href = link.get_attribute('href')
                    if href and 'linkedin.com' not in href and 'smartrecruiters.com' not in href and href != job_data.get('apply_link'):
                        job_data['company_website'] = href
                        logger.info(f"Found company website: {href}")
                        break
                else:
                    job_data['company_website'] = 'N/A'
            except Exception as e:
                logger.error(f"Error extracting company website: {str(e)}")
                job_data['company_website'] = 'N/A'
            
            # Extract Company LinkedIn
            try:
                linkedin_link = driver.find_element(By.CSS_SELECTOR, "a[href*='linkedin.com']")
                job_data['company_linkedin'] = linkedin_link.get_attribute('href')
                logger.info(f"Found LinkedIn: {job_data['company_linkedin']}")
            except NoSuchElementException:
                job_data['company_linkedin'] = 'N/A'
                job_data['company_linkedin'] = linkedin_link.get_attribute('href')
            except NoSuchElementException:
                job_data['company_linkedin'] = 'N/A'
            
            return job_data
            
        except Exception as e:
            logger.error(f"Error parsing job details: {str(e)}")
            return job_data
    
    @staticmethod
    def parse_smartrecruiters_data(driver) -> Dict[str, Any]:
        """
        Extract complete job and company data from SmartRecruiters page
        
        Args:
            driver: Selenium WebDriver instance
            
        Returns:
            Dictionary with complete job and company data
        """
        import time
        sr_data = {}
        
        try:
            # Wait for page to load
            time.sleep(2)
            
            # Extract job title
            try:
                title = driver.find_element(By.CSS_SELECTOR, "h1.job-title")
                sr_data['job_title'] = title.text.strip()
                logger.info(f"    SR Title: {sr_data['job_title']}")
            except NoSuchElementException:
                pass
            
            # Extract location
            try:
                location = driver.find_element(By.CSS_SELECTOR, "spl-job-location")
                location_text = location.get_attribute('formattedaddress')
                if location_text:
                    sr_data['location'] = location_text
                    logger.info(f"    SR Location: {location_text}")
            except NoSuchElementException:
                pass
            
            # Extract job type
            try:
                job_type = driver.find_element(By.CSS_SELECTOR, "li.job-detail[itemprop='employmentType']")
                sr_data['job_type'] = job_type.text.strip()
                logger.info(f"    SR Job Type: {sr_data['job_type']}")
            except NoSuchElementException:
                pass
            
            # Extract department
            try:
                department_elements = driver.find_elements(By.CSS_SELECTOR, "li.job-detail")
                for elem in department_elements:
                    text = elem.text.strip()
                    if text.startswith("Department:"):
                        sr_data['department'] = text.replace("Department:", "").strip()
                        logger.info(f"    SR Department: {sr_data['department']}")
                        break
            except NoSuchElementException:
                pass
            
            # Extract Company Description
            try:
                company_desc = driver.find_element(By.CSS_SELECTOR, "section#st-companyDescription div.wysiwyg")
                sr_data['company_description'] = company_desc.text.strip()
                logger.info(f"    SR Company Desc: {sr_data['company_description'][:100]}...")
            except NoSuchElementException:
                pass
            
            # Extract Job Description
            try:
                job_desc = driver.find_element(By.CSS_SELECTOR, "section#st-jobDescription div.wysiwyg")
                sr_data['job_description'] = job_desc.text.strip()
                logger.info(f"    SR Job Desc: {sr_data['job_description'][:100]}...")
            except NoSuchElementException:
                pass
            
            # Extract Qualifications
            try:
                qualifications = driver.find_element(By.CSS_SELECTOR, "section#st-qualifications div.wysiwyg")
                sr_data['qualifications'] = qualifications.text.strip()
                logger.info(f"    SR Qualifications: {sr_data['qualifications'][:100]}...")
            except NoSuchElementException:
                pass
            
            # Extract Additional Information
            try:
                additional_info = driver.find_element(By.CSS_SELECTOR, "section#st-additionalInformation div.wysiwyg")
                sr_data['additional_information'] = additional_info.text.strip()
                logger.info(f"    SR Additional Info: {sr_data['additional_information'][:100]}...")
            except NoSuchElementException:
                pass
            
            # Extract Company Website
            try:
                company_link = driver.find_element(By.CSS_SELECTOR, "header.jobad-header span.header-logo a")
                sr_data['company_website'] = company_link.get_attribute('href')
                logger.info(f"    SR Company Website: {sr_data['company_website']}")
            except NoSuchElementException:
                pass
            
            # Extract Company Logo
            try:
                logo_img = driver.find_element(By.CSS_SELECTOR, "header.jobad-header img")
                sr_data['company_logo'] = logo_img.get_attribute('src')
                logger.info(f"    SR Company Logo: {sr_data['company_logo']}")
            except NoSuchElementException:
                pass
            
            # Extract LinkedIn from links in the page
            try:
                linkedin_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='linkedin.com']")
                for link in linkedin_links:
                    href = link.get_attribute('href')
                    if href and 'company' in href:
                        sr_data['company_linkedin'] = href
                        logger.info(f"    SR LinkedIn: {href}")
                        break
            except NoSuchElementException:
                pass
            
            # Extract Twitter
            try:
                twitter_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='twitter.com']")
                if twitter_links:
                    sr_data['company_twitter'] = twitter_links[0].get_attribute('href')
                    logger.info(f"    SR Twitter: {sr_data['company_twitter']}")
            except NoSuchElementException:
                pass
            
            # Extract Instagram
            try:
                instagram_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='instagram.com']")
                if instagram_links:
                    sr_data['company_instagram'] = instagram_links[0].get_attribute('href')
                    logger.info(f"    SR Instagram: {sr_data['company_instagram']}")
            except NoSuchElementException:
                pass
            
            # Extract Posted Date
            try:
                date_posted = driver.find_element(By.CSS_SELECTOR, "meta[itemprop='datePosted']")
                sr_data['date_posted'] = date_posted.get_attribute('content')
                logger.info(f"    SR Date Posted: {sr_data['date_posted']}")
            except NoSuchElementException:
                pass
            
            return sr_data
            
        except Exception as e:
            logger.error(f"Error extracting SmartRecruiters data: {str(e)}")
            return sr_data
