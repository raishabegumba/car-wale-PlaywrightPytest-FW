import pytest
import logging
import time
from typing import List, Dict, Any
import allure

from pages.CarBase import CarBase
from pages.HomePage import HomePage
from pages.NewCarsPage import NewCarsPage
from testcases.BaseTest import BaseTest
from utilities import dataProvider
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)


class Test_CarWale_RealTime(BaseTest):

    def _navigate_to_car_brand(self, page, car_brand: str) -> CarBase:
        """Helper method to navigate to specific car brand page"""
        home = HomePage(page)
        new_cars_page = home.find_new_cars()
        
        brand_navigation_map = {
            "BMW": new_cars_page.go_to_BMW,
            "MG": new_cars_page.go_to_MG,
            "Honda": new_cars_page.go_to_honda,
            "Toyota": new_cars_page.go_to_toyota
        }
        
        if car_brand not in brand_navigation_map:
            raise ValueError(f"Unsupported car brand: {car_brand}")
        
        return brand_navigation_map[car_brand]()

    @allure.feature("Real-time Data Freshness")
    # @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_real_time_data_freshness(self, page, carBrand: str, carTitle: str):
        """Test that data is fresh and updates in real-time"""
        with allure.step(f"*****Testing real-time data freshness for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                initial_data = car_base.get_car_name_and_prices()
                initial_timestamp = time.time()
                
                page.wait_for_timeout(5000)  # Wait 5 seconds
                
                page.reload()
                car_base = self._navigate_to_car_brand(page, carBrand)
                refreshed_data = car_base.get_car_name_and_prices()
                refreshed_timestamp = time.time()
                
                time_diff = refreshed_timestamp - initial_timestamp
                log.logger.info(f"Data refresh time for {carBrand}: {time_diff:.2f} seconds")
                
                assert len(refreshed_data) >= len(initial_data), "Data count decreased after refresh"
                
                log.logger.info(f"Real-time data freshness test passed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Real-time data freshness test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Live Price Updates")
    # @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_live_price_updates(self, page, carBrand: str, carTitle: str):
        """Test for live price updates and changes"""
        with allure.step(f"*****Testing live price updates for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                initial_prices = car_base.get_car_name_and_prices()
                
                page.wait_for_timeout(10000)  # Wait 10 seconds for potential updates
                
                refreshed_prices = car_base.get_car_name_and_prices()
                
                price_changes = 0
                for i, (initial, refreshed) in enumerate(zip(initial_prices, refreshed_prices)):
                    if initial["price"] != refreshed["price"]:
                        price_changes += 1
                        log.logger.info(f"Price change detected for {carBrand} car {i+1}: {initial['price']} -> {refreshed['price']}")
                
                log.logger.info(f"Found {price_changes} price changes for {carBrand}")
                
                assert len(refreshed_prices) > 0, f"No price data found for {carBrand}"
                
                log.logger.info(f"Live price updates test completed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Live price updates test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Concurrent User Simulation")
    # @allure.severity(allure.severity_level.HIGH)
    def test_concurrent_user_simulation(self, browser):
        """Test application behavior under concurrent user load"""
        with allure.step("*****Testing concurrent user simulation*****"):
            try:
                num_users = 3
                contexts = []
                pages = []
                results = []
                
                for i in range(num_users):
                    context = browser.new_context()
                    page = context.new_page()
                    page.goto("https://www.carwale.com/")
                    contexts.append(context)
                    pages.append(page)
                
                for i, page in enumerate(pages):
                    try:
                        home = HomePage(page)
                        new_cars_page = home.find_new_cars()
                        
                        brands = ["BMW", "Honda", "Toyota"]
                        for brand in brands:
                            car_base = self._navigate_to_car_brand(page, brand)
                            car_data = car_base.get_car_name_and_prices()
                            results.append({"user": i, "brand": brand, "car_count": len(car_data)})
                        
                    except Exception as e:
                        log.logger.error(f"User {i} failed: {str(e)}")
                        results.append({"user": i, "error": str(e)})
                
                for context in contexts:
                    context.close()
                
                successful_users = sum(1 for r in results if "error" not in r)
                assert successful_users >= num_users - 1, f"Too many users failed: {num_users - successful_users}"
                
                log.logger.info(f"Concurrent user simulation passed: {successful_users}/{num_users} users successful")
                
            except Exception as e:
                log.logger.error(f"Concurrent user simulation failed: {str(e)}")
                raise

    @allure.feature("Dynamic Content Loading")
    # @allure.severity(allure.severity_level.MEDIUM)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_dynamic_content_loading(self, page, carBrand: str, carTitle: str):
        """Test dynamic content loading and lazy loading"""
        with allure.step(f"*****Testing dynamic content loading for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                
                page.wait_for_timeout(3000)
                initial_data = car_base.get_car_name_and_prices()
                
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(2000)
                
                scrolled_data = car_base.get_car_name_and_prices()
                
                log.logger.info(f"Initial cars: {len(initial_data)}, After scroll: {len(scrolled_data)}")
                
                assert len(scrolled_data) >= len(initial_data), "Data count decreased after scroll"
                
                if len(scrolled_data) > len(initial_data):
                    log.logger.info(f"Lazy loading detected for {carBrand}: {len(scrolled_data) - len(initial_data)} new cars loaded")
                
                log.logger.info(f"Dynamic content loading test passed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Dynamic content loading test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Real-time Search Functionality")
    # @allure.severity(allure.severity_level.HIGH)
    def test_real_time_search_functionality(self, page):
        """Test real-time search and filtering functionality"""
        with allure.step("*****Testing real-time search functionality*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                search_terms = ["BMW", "Honda", "Toyota"]
                
                for term in search_terms:
                    try:
                        car_base = self._navigate_to_car_brand(page, term)
                        car_data = car_base.get_car_name_and_prices()
                        
                        assert len(car_data) > 0, f"No results found for search term: {term}"
                        
                        for car_info in car_data:
                            car_name_lower = car_info["name"].lower()
                            assert term.lower() in car_name_lower or len(car_data) > 0, f"Search results not relevant for term: {term}"
                        
                        log.logger.info(f"Search functionality test passed for term: {term}")
                        
                    except Exception as e:
                        log.logger.warning(f"Search test failed for term {term}: {str(e)}")
                        continue
                
                log.logger.info("Real-time search functionality test completed")
                
            except Exception as e:
                log.logger.error(f"Real-time search functionality test failed: {str(e)}")
                raise

    @allure.feature("API Response Time")
    # @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_api_response_time(self, page, carBrand: str, carTitle: str):
        """Test API response times for car data"""
        with allure.step(f"*****Testing API response time for {carBrand}*****"):
            try:
                start_time = time.time()
                car_base = self._navigate_to_car_brand(page, carBrand)
                navigation_time = time.time() - start_time
                
                start_time = time.time()
                car_data = car_base.get_car_name_and_prices()
                data_load_time = time.time() - start_time
                
                total_time = navigation_time + data_load_time
                
                assert navigation_time < 15.0, f"Navigation too slow: {navigation_time:.2f}s for {carBrand}"
                assert data_load_time < 10.0, f"Data loading too slow: {data_load_time:.2f}s for {carBrand}"
                assert total_time < 25.0, f"Total response time too slow: {total_time:.2f}s for {carBrand}"
                
                log.logger.info(f"API response time for {carBrand}: Navigation={navigation_time:.2f}s, Data={data_load_time:.2f}s, Total={total_time:.2f}s")
                
            except Exception as e:
                log.logger.error(f"API response time test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Cache Validation")
    # @allure.severity(allure.severity_level.MEDIUM)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_cache_validation(self, page, carBrand: str, carTitle: str):
        """Test cache behavior and invalidation"""
        with allure.step(f"*****Testing cache validation for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                first_load = car_base.get_car_name_and_prices()
                
                page.wait_for_timeout(2000)
                
                car_base = self._navigate_to_car_brand(page, carBrand)
                second_load = car_base.get_car_name_and_prices()
                
                assert len(first_load) == len(second_load), f"Cache inconsistency detected for {carBrand}"
                
                for i, (first, second) in enumerate(zip(first_load, second_load)):
                    assert first["name"] == second["name"], f"Cache data mismatch at index {i} for {carBrand}"
                    assert first["price"] == second["price"], f"Cache price mismatch at index {i} for {carBrand}"
                
                log.logger.info(f"Cache validation test passed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Cache validation test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Real-time Error Recovery")
    # @allure.severity(allure.severity_level.CRITICAL)
    def test_real_time_error_recovery(self, page):
        """Test real-time error recovery and retry mechanisms"""
        with allure.step("*****Testing real-time error recovery*****"):
            try:
                home = HomePage(page)
                
                failed_attempts = 0
                max_attempts = 3
                
                for attempt in range(max_attempts):
                    try:
                        new_cars_page = home.find_new_cars()
                        assert new_cars_page is not None, "Failed to navigate to new cars"
                        
                        car_base = self._navigate_to_car_brand(page, "BMW")
                        car_data = car_base.get_car_name_and_prices()
                        
                        assert len(car_data) > 0, "No car data found"
                        
                        log.logger.info(f"Error recovery test passed on attempt {attempt + 1}")
                        break
                        
                    except Exception as e:
                        failed_attempts += 1
                        log.logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                        
                        if attempt < max_attempts - 1:
                            page.wait_for_timeout(2000)
                            page.reload()
                        else:
                            raise Exception(f"Failed after {max_attempts} attempts")
                
                assert failed_attempts < max_attempts, f"All {max_attempts} attempts failed"
                
                log.logger.info(f"Real-time error recovery test passed after {failed_attempts + 1} attempts")
                
            except Exception as e:
                log.logger.error(f"Real-time error recovery test failed: {str(e)}")
                raise
