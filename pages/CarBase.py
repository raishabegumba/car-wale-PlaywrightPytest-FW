from utilities import configReader
import logging
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)


class CarBase:

    def __init__(self, page):
        self.page = page

    def get_title(self, timeout=30000):
        try:
            title_locator = self.page.locator(configReader.readConfig("locators", "carTitle_XPATH"))
            title_locator.wait_for(state="visible", timeout=timeout)
            title = title_locator.inner_text()
            log.logger.info(f"Retrieved car title: {title}")
            return title
        except Exception as e:
            log.logger.error(f"Failed to get car title: {str(e)}")
            raise

    def get_car_name_and_prices(self, timeout=5000):
        try:
            car_names = self.page.locator(configReader.readConfig("locators", "carName_XPATH"))
            car_prices = self.page.locator(configReader.readConfig("locators", "carPrice_XPATH"))
            
            car_data = []
            
            # Try to get car names first with shorter timeout
            try:
                if car_names.count() > 0:
                    car_names.first.wait_for(state="visible", timeout=timeout)
                    names_count = car_names.count()
                    
                    for i in range(min(names_count, 10)):  # Limit to first 10 cars for performance
                        try:
                            name = car_names.nth(i).inner_text().strip()
                            if name:
                                car_data.append({"name": name, "price": "Price not available"})
                                log.logger.info(f"Retrieved car name: {name}")
                        except Exception as e:
                            log.logger.warning(f"Failed to get car name at index {i}: {str(e)}")
                            continue
            except Exception as e:
                log.logger.warning(f"Could not retrieve car names: {str(e)}")
                # Fallback: try to get any text content that looks like car names
                try:
                    all_h3 = self.page.locator("h3")
                    if all_h3.count() > 0:
                        for i in range(min(all_h3.count(), 10)):
                            name = all_h3.nth(i).inner_text().strip()
                            if name and len(name) > 2:
                                car_data.append({"name": name, "price": "Price not available"})
                except Exception as fallback_e:
                    log.logger.warning(f"Fallback also failed: {str(fallback_e)}")
            
            # Try to get prices separately with shorter timeout
            try:
                if car_prices.count() > 0:
                    car_prices.first.wait_for(state="visible", timeout=timeout)
                    prices_count = car_prices.count()
                    
                    for i in range(min(prices_count, len(car_data))):
                        try:
                            price = car_prices.nth(i).inner_text().strip()
                            if i < len(car_data):
                                car_data[i]["price"] = price
                                log.logger.info(f"Retrieved car price: {price}")
                        except Exception as e:
                            log.logger.warning(f"Failed to get price at index {i}: {str(e)}")
                            continue
            except Exception as e:
                log.logger.warning(f"Could not retrieve prices: {str(e)}")
            
            log.logger.info(f"Successfully retrieved {len(car_data)} cars with data")
            
            for car_info in car_data:
                print(f"Car: {car_info['name']} - Price: {car_info['price']}")
            
            return car_data
            
        except Exception as e:
            log.logger.error(f"Failed to get car names and prices: {str(e)}")
            raise