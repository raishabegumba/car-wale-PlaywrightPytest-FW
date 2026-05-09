import logging
from pages.BMWCarsPage import BMWCarsPage
from pages.BasePage import BasePage
from pages.HondaCarsPage import HondaCarsPage
from pages.MGCarsPage import MGCarsPage
from pages.ToyotaCarsPage import ToyotaCarsPage
from typing import Union
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)


class NewCarsPage(BasePage):

    def __init__(self, page):
        super().__init__(page)

    def go_to_toyota(self) -> ToyotaCarsPage:
        try:
            # Use more specific locator for Firefox compatibility
            self.page.locator("text=Toyota Cars").first.click()
            return ToyotaCarsPage(self.page)
        except Exception as e:
            log.logger.warning(f"Primary Toyota navigation failed: {str(e)}")
            try:
                self.page.goto("https://www.carwale.com/toyota-cars/")
                self.page.wait_for_load_state("domcontentloaded")
                return ToyotaCarsPage(self.page)
            except Exception as fallback_error:
                log.logger.error(f"Fallback Toyota navigation failed: {str(fallback_error)}")
                raise

    def go_to_BMW(self) -> BMWCarsPage:
        try:
            self.click("Bmw_XPATH")
            return BMWCarsPage(self.page)
        except Exception as e:
            log.logger.warning(f"Primary BMW navigation failed: {str(e)}")
            try:
                self.page.goto("https://www.carwale.com/bmw-cars/")
                self.page.wait_for_load_state("domcontentloaded")
                return BMWCarsPage(self.page)
            except Exception as fallback_error:
                log.logger.error(f"Fallback BMW navigation failed: {str(fallback_error)}")
                raise

    def go_to_honda(self) -> HondaCarsPage:
        try:
            self.click("honda_XPATH")
            return HondaCarsPage(self.page)
        except Exception as e:
            log.logger.warning(f"Primary Honda navigation failed: {str(e)}")
            try:
                self.page.goto("https://www.carwale.com/honda-cars/")
                self.page.wait_for_load_state("domcontentloaded")
                return HondaCarsPage(self.page)
            except Exception as fallback_error:
                log.logger.error(f"Fallback Honda navigation failed: {str(fallback_error)}")
                raise

    def go_to_MG(self) -> MGCarsPage:
        try:
            self.click("MG_XPATH")
            return MGCarsPage(self.page)
        except Exception as e:
            log.logger.warning(f"Primary MG navigation failed: {str(e)}")
            try:
                self.page.goto("https://www.carwale.com/mg-cars/")
                self.page.wait_for_load_state("domcontentloaded")
                return MGCarsPage(self.page)
            except Exception as fallback_error:
                log.logger.error(f"Fallback MG navigation failed: {str(fallback_error)}")
                raise