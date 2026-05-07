import logging
from pages.BasePage import BasePage
from pages.NewCarsPage import NewCarsPage
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)


class HomePage(BasePage):

    def __init__(self, page):
       super().__init__(page)

    def find_new_cars(self):
        """Navigate to new cars page"""
        try:
            # Try primary navigation first
            self.move_to("newCar_XPATH")
            self.click("findNewCars_XPATH")
            self.page.wait_for_timeout(1000)  # Reduced from 2000ms
            return NewCarsPage(self.page)
        except Exception as e:
            log.logger.warning(f"Primary navigation failed: {str(e)}")
            try:
                # Fallback: direct navigation
                self.page.goto("https://www.carwale.com/new-cars/")
                self.page.wait_for_load_state("domcontentloaded")  # Faster than networkidle
                return NewCarsPage(self.page)
            except Exception as fallback_error:
                log.logger.error(f"Fallback navigation also failed: {str(fallback_error)}")
                raise

    def go_to_used_cars(self):
        pass

    def go_to_search_cars(self):
        pass
