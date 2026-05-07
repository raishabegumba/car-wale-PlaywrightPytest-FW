from utilities import configReader
import logging
import allure

from utilities.LogUtil import Logger

log = Logger(__name__,logging.INFO)

class BasePage:

    def __init__(self,page):
        self.page = page

    def click(self, locator, timeout=10000):
        with allure.step(f"Clicking on an Element {locator}"):
            try:
                element = self.page.locator(configReader.readConfig("locators",locator))
                element.wait_for(state="visible", timeout=timeout)
                element.click()
                log.logger.info(f"Successfully clicked on element {locator}")
            except Exception as e:
                log.logger.error(f"Failed to click on element {locator}: {str(e)}")
                raise

    def type(self, locator, value, timeout=10000):
        with allure.step(f"Typing in an Element {locator} and entered value as {value}"):
            try:
                element = self.page.locator(configReader.readConfig("locators",locator))
                element.wait_for(state="visible", timeout=timeout)
                element.fill(value)
                log.logger.info(f"Successfully typed in element {locator} with value {value}")
            except Exception as e:
                log.logger.error(f"Failed to type in element {locator}: {str(e)}")
                raise

    def move_to(self, locator, timeout=10000):
        with allure.step(f"Moving to an Element {locator}"):
            try:
                element = self.page.locator(configReader.readConfig("locators",locator))
                element.wait_for(state="visible", timeout=timeout)
                element.hover()
                log.logger.info(f"Successfully moved to element {locator}")
            except Exception as e:
                log.logger.error(f"Failed to move to element {locator}: {str(e)}")
                raise
