from pages.BasePage import BasePage


class SearchCarsPage(BasePage):

    def __init__(self, page):
        super().__init__(page)

    def search_cars(self, search_query: str):
        """
        Search for cars using the search input field
        
        Args:
            search_query: The search term to look for
        """
        self.type("searchCars_XPATH", search_query)
        self.page.press(self.page.locator("//input[@placeholder='Search']"), "Enter")
