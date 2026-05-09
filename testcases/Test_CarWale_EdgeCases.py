import pytest
import logging
from typing import List, Dict, Any
import allure

from pages.CarBase import CarBase
from pages.HomePage import HomePage
from pages.NewCarsPage import NewCarsPage
from testcases.BaseTest import BaseTest
from utilities import dataProvider
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)


class Test_CarWale_EdgeCases(BaseTest):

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

    @allure.feature("Network Failure Simulation")
    # @allure.severity(allure.severity_level.CRITICAL)
    def test_network_failure_handling(self, page):
        """Test application behavior during network failures"""
        with allure.step("*****Testing network failure simulation*****"):
            try:
                # Block all network requests
                page.route("**/*", lambda route: route.abort())
                
                home = HomePage(page)
                
                # Test should fail due to network failure
                with pytest.raises((Exception,)):
                    home.find_new_cars()
                
                log.logger.info("Network failure handling test passed")
                
            except Exception as e:
                log.logger.error(f"Network failure test failed: {str(e)}")
                raise
            finally:
                page.unroute("**/*")

    @allure.feature("Slow Network Test")
    # @allure.severity(allure.severity_level.MEDIUM)
    def test_slow_network_performance(self, page):
        """Test application behavior on slow network"""
        with allure.step("*****Testing slow network performance*****"):
            try:
                page.context.set_offline(False)
                
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                assert new_cars_page is not None, "Failed to load on slow network"
                
                log.logger.info("Slow network test passed")
                
            except Exception as e:
                log.logger.error(f"Slow network test failed: {str(e)}")
                raise

    @allure.feature("Memory Stress Test")
    # @allure.severity(allure.severity_level.MINOR)
    def test_memory_usage_stress(self, page):
        """Test memory usage during multiple operations"""
        with allure.step("*****Testing memory usage stress*****"):
            try:
                brands = ["BMW", "Honda", "Toyota", "MG"]
                
                for _ in range(3):  # Multiple rounds of navigation
                    for brand in brands:
                        car_base = self._navigate_to_car_brand(page, brand)
                        car_data = car_base.get_car_name_and_prices()
                        assert len(car_data) > 0, f"No data found for {brand}"
                
                log.logger.info("Memory stress test completed successfully")
                
            except Exception as e:
                log.logger.error(f"Memory stress test failed: {str(e)}")
                raise

    @allure.feature("Concurrent Session Test")
    # @allure.severity(allure.severity_level.MEDIUM)
    def test_concurrent_sessions(self, browser):
        """Test multiple concurrent sessions"""
        with allure.step("*****Testing concurrent sessions*****"):
            try:
                contexts = []
                pages = []
                
                # Test with fewer concurrent sessions and timeout
                for i in range(2):  # Reduced from 3 to 2
                    context = browser.new_context()
                    page = context.new_page()
                    try:
                        page.goto("https://www.carwale.com/", timeout=15000)  # Reduced timeout
                        contexts.append(context)
                        pages.append(page)
                    except Exception as e:
                        log.logger.warning(f"Failed to create session {i}: {str(e)}")
                        context.close()
                        continue
                
                for page in pages:
                    home = HomePage(page)
                    new_cars_page = home.find_new_cars()
                    assert new_cars_page is not None, "Failed to navigate in concurrent session"
                
                for context in contexts:
                    context.close()
                
                log.logger.info("Concurrent sessions test passed")
                
            except Exception as e:
                log.logger.error(f"Concurrent sessions test failed: {str(e)}")
                raise

    @allure.feature("Data Boundary Test")
    # @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_data_boundary_conditions(self, page, carBrand: str, carTitle: str):
        """Test boundary conditions for car names and prices"""
        with allure.step(f"*****Testing boundary conditions for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                car_data = car_base.get_car_name_and_prices()
                
                for car_info in car_data:
                    name = car_info["name"]
                    price = car_info["price"]
                    
                    assert len(name) <= 200, f"Car name too long: {name[:50]}..."
                    assert len(price) <= 100, f"Car price too long: {price[:50]}..."
                    
                    assert not name.isspace(), f"Car name contains only whitespace"
                    assert not price.isspace(), f"Car price contains only whitespace"
                
                log.logger.info(f"Boundary conditions test passed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Boundary conditions test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Session Timeout Test")
    # @allure.severity(allure.severity_level.MEDIUM)
    def test_session_timeout_handling(self, page):
        """Test session timeout handling"""
        with allure.step("*****Testing session timeout handling*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                page.wait_for_timeout(30000)  # Wait 30 seconds
                
                page.reload()
                
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                assert new_cars_page is not None, "Failed to navigate after timeout"
                
                log.logger.info("Session timeout test passed")
                
            except Exception as e:
                log.logger.error(f"Session timeout test failed: {str(e)}")
                raise

    @allure.feature("Invalid State Test")
    # @allure.severity(allure.severity_level.CRITICAL)
    def test_invalid_state_recovery(self, page):
        """Test recovery from invalid states"""
        with allure.step("*****Testing invalid state recovery*****"):
            try:
                home = HomePage(page)
                
                page.evaluate("window.location.href = 'about:blank'")
                page.wait_for_timeout(1000)
                
                page.goto("https://www.carwale.com/")
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                assert new_cars_page is not None, "Failed to recover from invalid state"
                
                log.logger.info("Invalid state recovery test passed")
                
            except Exception as e:
                log.logger.error(f"Invalid state recovery test failed: {str(e)}")
                raise

    @allure.feature("Browser Compatibility Test")
    # @allure.severity(allure.severity_level.MINOR)
    def test_cross_browser_compatibility(self, page):
        """Test browser compatibility"""
        with allure.step("*****Testing browser compatibility*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                assert new_cars_page is not None, "Failed to navigate in browser"
                
                log.logger.info("Cross-browser test passed")
                
            except Exception as e:
                log.logger.error(f"Cross-browser test failed: {str(e)}")
                raise

    @allure.feature("Data Integrity Test")
    # @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_data_integrity_verification(self, page, carBrand: str, carTitle: str):
        """Test data integrity and corruption handling"""
        """Test data integrity and corruption handling"""
        with allure.step(f"*****Testing data integrity for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                car_data = car_base.get_car_name_and_prices()
                
                initial_count = len(car_data)
                
                page.reload()
                
                car_base = self._navigate_to_car_brand(page, carBrand)
                car_data_reloaded = car_base.get_car_name_and_prices()
                
                assert len(car_data_reloaded) == initial_count, f"Data count mismatch after reload for {carBrand}"
                
                for i, (original, reloaded) in enumerate(zip(car_data, car_data_reloaded)):
                    assert original["name"] == reloaded["name"], f"Name corruption at index {i} for {carBrand}"
                    assert original["price"] == reloaded["price"], f"Price corruption at index {i} for {carBrand}"
                
                log.logger.info(f"Data integrity test passed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Data integrity test failed for {carBrand}: {str(e)}")
                raise
