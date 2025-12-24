"""Selenium WebDriver management"""

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from typing import Optional
from .logger import get_logger

logger = get_logger(__name__)


class DriverManager:
    """Manages Selenium WebDriver instances"""
    
    def __init__(self, headless: bool = False, implicit_wait: int = 20):
        """
        Initialize driver manager
        
        Args:
            headless: Run browser in headless mode
            implicit_wait: Implicit wait timeout in seconds
        """
        self.headless = headless
        self.implicit_wait = implicit_wait
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None
    
    def setup_driver(self) -> webdriver.Chrome:
        """
        Initialize Chrome driver with options
        
        Returns:
            Configured Chrome WebDriver instance
        """
        logger.info("Setting up Chrome WebDriver...")
        
        options = webdriver.ChromeOptions()
        options.add_argument('--start-maximized')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        if self.headless:
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
        
        try:
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )
            self.wait = WebDriverWait(self.driver, self.implicit_wait)
            logger.info("WebDriver initialized successfully")
            return self.driver
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise
    
    def get_driver(self) -> webdriver.Chrome:
        """Get the current driver instance or create a new one"""
        if self.driver is None:
            return self.setup_driver()
        return self.driver
    
    def get_wait(self) -> WebDriverWait:
        """Get the WebDriverWait instance"""
        if self.wait is None:
            raise RuntimeError("Driver not initialized. Call setup_driver() first.")
        return self.wait
    
    def quit(self):
        """Quit the driver and cleanup"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed successfully")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {str(e)}")
            finally:
                self.driver = None
                self.wait = None
