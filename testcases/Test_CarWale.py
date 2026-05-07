import pytest
import logging
from typing import Dict, Any

from pages.CarBase import CarBase
from pages.HomePage import HomePage
from pages.NewCarsPage import NewCarsPage
from testcases.BaseTest import BaseTest
import allure

from utilities import dataProvider
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)


class Test_CarWale(BaseTest):

    def _navigate_to_car_brand(self, page, car_brand: str) -> CarBase:
        """
        Helper method to navigate to specific car brand page
        
        Args:
            page: Playwright page object
            car_brand: Name of the car brand
            
        Returns:
            CarBase object for the brand page
        """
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
        
        log.logger.info(f"Navigating to {car_brand} cars page")
        return brand_navigation_map[car_brand]()

    @allure.feature("Find New Cars Test")
    # @allure.severity(allure.severity_level.MINOR)
    def test_finding_new_cars(self, page):
        with allure.step("*****Executing Finding New Cars Test*****"):
            try:
                home = HomePage(page)
                new_cars_page = home.find_new_cars()
                assert new_cars_page is not None, "Failed to navigate to new cars page"
                log.logger.info("Successfully navigated to new cars page")
            except Exception as e:
                log.logger.error(f"Test failed: {str(e)}")
                raise

    @allure.feature("Select Cars Test")
    # @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_select_cars(self, page, carBrand: str, carTitle: str):
        with allure.step(f"*****Executing Select Cars Test for {carBrand}*****"):
            try:
                log.logger.info(f"Testing car brand: {carBrand}")
                
                car_base = self._navigate_to_car_brand(page, carBrand)
                
                title = car_base.get_title()
                log.logger.info(f"Retrieved car title: {title}")
                
                assert title == carTitle, f"Expected title '{carTitle}' but got '{title}'"
                log.logger.info(f"Title verification passed for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Test failed for {carBrand}: {str(e)}")
                raise

    @allure.feature("Car Name and Price Test")
    # @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("carBrand,carTitle", dataProvider.get_data("NewCarsTest"))
    def test_print_car_name_prices(self, page, carBrand: str, carTitle: str):
        with allure.step(f"*****Executing Car Name and Price Test for {carBrand}*****"):
            try:
                log.logger.info(f"Testing car prices for brand: {carBrand}")
                
                car_base = self._navigate_to_car_brand(page, carBrand)
                
                title = car_base.get_title()
                log.logger.info(f"Retrieved car title: {title}")
                
                assert title == carTitle, f"Expected title '{carTitle}' but got '{title}'"
                
                car_data = car_base.get_car_name_and_prices()
                assert len(car_data) > 0, f"No car data found for {carBrand}"
                
                log.logger.info(f"Successfully retrieved {len(car_data)} cars with prices for {carBrand}")
                
            except Exception as e:
                log.logger.error(f"Test failed for {carBrand}: {str(e)}")
                raise