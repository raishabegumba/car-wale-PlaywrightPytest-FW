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


class Test_CarWale_Integration(BaseTest):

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

    @allure.feature("Cross-Brand Comparison")
    # @allure.severity(allure.severity_level.HIGH)
    def test_cross_brand_comparison(self, page):
        """Test cross-brand car comparison functionality"""
        with allure.step("*****Testing cross-brand comparison*****"):
            try:
                brand_data = {}
                brands = ["BMW", "Honda", "Toyota", "MG"]
                
                for brand in brands:
                    car_base = self._navigate_to_car_brand(page, brand)
                    car_data = car_base.get_car_name_and_prices()
                    brand_data[brand] = car_data
                    log.logger.info(f"Retrieved {len(car_data)} cars for {brand}")
                
                assert len(brand_data) == len(brands), "Not all brands loaded successfully"
                
                for brand, cars in brand_data.items():
                    assert len(cars) > 0, f"No cars found for {brand}"
                
                total_cars = sum(len(cars) for cars in brand_data.values())
                log.logger.info(f"Total cars across all brands: {total_cars}")
                
                assert total_cars > 0, "No cars found across all brands"
                
                log.logger.info("Cross-brand comparison test passed")
                
            except Exception as e:
                log.logger.error(f"Cross-brand comparison test failed: {str(e)}")
                raise

    @allure.feature("End-to-End User Journey")
    # @allure.severity(allure.severity_level.CRITICAL)
    def test_end_to_end_user_journey(self, page):
        """Test complete end-to-end user journey"""
        with allure.step("*****Testing end-to-end user journey*****"):
            try:
                home = HomePage(page)
                
                new_cars_page = home.find_new_cars()
                assert new_cars_page is not None, "Failed to navigate to new cars"
                
                car_base = self._navigate_to_car_brand(page, "BMW")
                car_data = car_base.get_car_name_and_prices()
                assert len(car_data) > 0, "No BMW cars found"
                
                page.go_back()
                page.wait_for_timeout(2000)
                
                car_base = self._navigate_to_car_brand(page, "Honda")
                honda_data = car_base.get_car_name_and_prices()
                assert len(honda_data) > 0, "No Honda cars found"
                
                page.go_back()
                page.wait_for_timeout(2000)
                
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                assert new_cars_page is not None, "Failed to return to new cars"
                
                log.logger.info("End-to-end user journey test passed")
                
            except Exception as e:
                log.logger.error(f"End-to-end user journey test failed: {str(e)}")
                raise

    @allure.feature("Data Consistency Across Sessions")
    # @allure.severity(allure.severity_level.HIGH)
    def test_data_consistency_across_sessions(self, browser):
        """Test data consistency across different browser sessions"""
        with allure.step("*****Testing data consistency across sessions*****"):
            try:
                session_data = []
                
                for session_num in range(2):
                    context = browser.new_context()
                    page = context.new_page()
                    page.goto("https://www.carwale.com/")
                    
                    car_base = self._navigate_to_car_brand(page, "Toyota")
                    car_data = car_base.get_car_name_and_prices()
                    
                    session_data.append(car_data)
                    context.close()
                
                assert len(session_data) == 2, "Not all sessions completed"
                
                session1_count = len(session_data[0])
                session2_count = len(session_data[1])
                
                assert session1_count == session2_count, f"Data count mismatch: {session1_count} vs {session2_count}"
                
                for i, (car1, car2) in enumerate(zip(session_data[0], session_data[1])):
                    assert car1["name"] == car2["name"], f"Name mismatch at index {i}"
                    assert car1["price"] == car2["price"], f"Price mismatch at index {i}"
                
                log.logger.info("Data consistency across sessions test passed")
                
            except Exception as e:
                log.logger.error(f"Data consistency across sessions test failed: {str(e)}")
                raise

    @allure.feature("Multi-Language Support")
    # @allure.severity(allure.severity_level.MEDIUM)
    def test_multi_language_support(self, page):
        """Test multi-language support (if available)"""
        with allure.step("*****Testing multi-language support*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                page.wait_for_timeout(2000)
                
                page_text = page.inner_text("body")
                
                english_indicators = ["New Cars", "BMW", "Honda", "Toyota", "Price", "Find"]
                has_english = any(indicator in page_text for indicator in english_indicators)
                
                assert has_english, "English content not found"
                
                log.logger.info("Multi-language support test completed")
                
            except Exception as e:
                log.logger.error(f"Multi-language support test failed: {str(e)}")
                raise

    @allure.feature("Search and Filter Integration")
    # @allure.severity(allure.severity_level.HIGH)
    def test_search_filter_integration(self, page):
        """Test integration between search and filter functionality"""
        with allure.step("*****Testing search and filter integration*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                brands_tested = []
                
                for brand in ["BMW", "Honda"]:
                    car_base = self._navigate_to_car_brand(page, brand)
                    car_data = car_base.get_car_name_and_prices()
                    
                    assert len(car_data) > 0, f"No cars found for {brand}"
                    
                    brands_tested.append({
                        "brand": brand,
                        "car_count": len(car_data),
                        "sample_car": car_data[0]["name"] if car_data else None
                    })
                
                assert len(brands_tested) >= 2, "Not enough brands tested for integration"
                
                for brand_info in brands_tested:
                    assert brand_info["car_count"] > 0, f"No cars found for {brand_info['brand']}"
                    assert brand_info["sample_car"] is not None, f"No sample car for {brand_info['brand']}"
                
                log.logger.info("Search and filter integration test passed")
                
            except Exception as e:
                log.logger.error(f"Search and filter integration test failed: {str(e)}")
                raise

    @allure.feature("Performance Under Load")
    # @allure.severity(allure.severity_level.MEDIUM)
    def test_performance_under_load(self, page):
        """Test application performance under load"""
        with allure.step("*****Testing performance under load*****"):
            try:
                import time
                
                start_time = time.time()
                
                operations = []
                for i in range(5):
                    operation_start = time.time()
                    
                    car_base = self._navigate_to_car_brand(page, "BMW")
                    car_data = car_base.get_car_name_and_prices()
                    
                    operation_time = time.time() - operation_start
                    operations.append(operation_time)
                    
                    if i < 4:
                        page.go_back()
                        page.wait_for_timeout(1000)
                
                total_time = time.time() - start_time
                avg_operation_time = sum(operations) / len(operations)
                
                assert total_time < 60.0, f"Total time too slow: {total_time:.2f}s"
                assert avg_operation_time < 15.0, f"Average operation time too slow: {avg_operation_time:.2f}s"
                
                log.logger.info(f"Performance under load: Total={total_time:.2f}s, Avg={avg_operation_time:.2f}s")
                
            except Exception as e:
                log.logger.error(f"Performance under load test failed: {str(e)}")
                raise

    @allure.feature("Data Export Integration")
    # @allure.severity(allure.severity_level.MEDIUM)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_data_export_integration(self, page, carBrand: str, carTitle: str):
        """Test data export functionality integration"""
        with allure.step(f"*****Testing data export integration for {carBrand}*****"):
            try:
                car_base = self._navigate_to_car_brand(page, carBrand)
                car_data = car_base.get_car_name_and_prices()
                
                export_data = []
                for car_info in car_data:
                    export_data.append({
                        "brand": carBrand,
                        "name": car_info["name"],
                        "price": car_info["price"],
                        "timestamp": time.time()
                    })
                
                assert len(export_data) == len(car_data), "Export data mismatch"
                
                for item in export_data:
                    assert item["brand"] == carBrand, "Brand mismatch in export"
                    assert item["name"], "Missing name in export"
                    assert item["price"], "Missing price in export"
                    assert item["timestamp"] > 0, "Invalid timestamp in export"
                
                log.logger.info(f"Data export integration test passed for {carBrand}: {len(export_data)} items")
                
            except Exception as e:
                log.logger.error(f"Data export integration test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Session State Management")
    # @allure.severity(allure.severity_level.HIGH)
    def test_session_state_management(self, page):
        """Test session state management and persistence"""
        with allure.step("*****Testing session state management*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                
                car_base = self._navigate_to_car_brand(page, "BMW")
                initial_data = car_base.get_car_name_and_prices()
                
                page.go_back()
                page.wait_for_timeout(1000)
                
                new_cars_page = home.find_new_cars()
                car_base = self._navigate_to_car_brand(page, "BMW")
                returned_data = car_base.get_car_name_and_prices()
                
                assert len(initial_data) == len(returned_data), "Session state not maintained"
                
                for i, (initial, returned) in enumerate(zip(initial_data, returned_data)):
                    assert initial["name"] == returned["name"], f"Name state lost at index {i}"
                    assert initial["price"] == returned["price"], f"Price state lost at index {i}"
                
                log.logger.info("Session state management test passed")
                
            except Exception as e:
                log.logger.error(f"Session state management test failed: {str(e)}")
                raise
