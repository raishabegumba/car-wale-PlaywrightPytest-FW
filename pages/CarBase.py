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
            # Wait for page to be fully loaded
            self.page.wait_for_load_state("domcontentloaded")
            self.page.wait_for_timeout(2000)  # Additional wait for dynamic content
            
            car_data = []
            
            # Multiple fallback strategies for car names
            name_strategies = [
                # Fallback 1: all h3 elements (most reliable for car names)
                lambda: self._get_names_from_h3(),
                # Fallback 2: all h2 elements  
                lambda: self._get_names_from_h2(),
                # Primary strategy: configured locators (use last as fallback)
                lambda: self._get_names_from_config(),
                # Fallback 3: elements with car-related text (most aggressive filtering)
                lambda: self._get_names_from_text_patterns()
            ]
            
            # Multiple fallback strategies for prices
            price_strategies = [
                # Primary strategy: configured locators
                lambda: self._get_prices_from_config(),
                # Fallback 1: elements with price text
                lambda: self._get_prices_from_text(),
                # Fallback 2: elements with currency symbols
                lambda: self._get_prices_from_currency()
            ]
            
            # Try each strategy until we get data
            for strategy in name_strategies:
                try:
                    names = strategy()
                    if names and len(names) > 0:
                        car_data = [{"name": name, "price": "Price not available"} for name in names[:10]]
                        log.logger.info(f"Successfully retrieved {len(car_data)} car names using strategy")
                        break
                except Exception as e:
                    log.logger.debug(f"Name strategy failed: {str(e)}")
                    continue
            
            # If we have car names, try to get prices
            if car_data:
                for strategy in price_strategies:
                    try:
                        prices = strategy()
                        if prices and len(prices) > 0:
                            for i, price in enumerate(prices[:len(car_data)]):
                                car_data[i]["price"] = price
                            log.logger.info(f"Successfully retrieved {len(prices)} prices using strategy")
                            break
                    except Exception as e:
                        log.logger.debug(f"Price strategy failed: {str(e)}")
                        continue
            
            log.logger.info(f"Successfully retrieved {len(car_data)} cars with data")
            
            for car_info in car_data:
                print(f"Car: {car_info['name']} - Price: {car_info['price']}")
            
            return car_data
            
        except Exception as e:
            log.logger.error(f"Failed to get car names and prices: {str(e)}")
            raise

    def _get_names_from_config(self):
        car_names = self.page.locator(configReader.readConfig("locators", "carName_XPATH"))
        if car_names.count() > 0:
            car_names.first.wait_for(state="visible", timeout=5000)
            return [car_names.nth(i).inner_text().strip() for i in range(min(car_names.count(), 10))]
        return []

    def _get_names_from_h3(self):
        all_h3 = self.page.locator("h3:visible")
        if all_h3.count() > 0:
            return [h3.inner_text().strip() for h3 in all_h3.all()[:10] if len(h3.inner_text().strip()) > 2]
        return []

    def _get_names_from_h2(self):
        all_h2 = self.page.locator("h2:visible")
        if all_h2.count() > 0:
            return [h2.inner_text().strip() for h2 in all_h2.all()[:10] if len(h2.inner_text().strip()) > 2]
        return []

    def _get_names_from_text_patterns(self):
        # Look for elements that might contain car names
        patterns = [
            "//*[contains(text(), 'Series')]",
            "//*[contains(text(), 'X')]",
            "//*[contains(text(), 'M')]"
        ]
        names = []
        for pattern in patterns:
            try:
                elements = self.page.locator(pattern)
                if elements.count() > 0:
                    for element in elements.all()[:5]:
                        text = element.inner_text().strip()
                        # Better filtering: exclude long descriptions, look for car-like names
                        if text and len(text) > 2 and len(text) < 100 and self._is_likely_car_name(text):
                            names.append(text)
            except Exception as e:
                log.logger.debug(f"Pattern {pattern} failed: {str(e)}")
                continue
        return names[:10]

    def _is_likely_car_name(self, text):
        """Check if text is likely a car name vs description"""
        # Exclude very long texts
        if len(text) > 30:
            return False
        
        # Exclude common description words
        description_words = ['offering', 'reliability', 'synonym', 'thousands', 'trouble', 'popular', 'brands', 'motorsport', 'endurance', 'collaboration', 'flagship', 'unmatched', 'cult', 'following', 'internationally', 'renowned', 'hybrid', 'powertrains', 'affluent', 'motorsport', 'agreement', 'technology', 'sharing', 'joint', 'operations', 'manufacturing', 'facility', 'inaugural', 'market', 'share', 'presence', 'segments', 'loyal', 'reputation', 'sedans', 'suvs', 'engineering', 'excellence', 'efficiency', 'smooth', 'comfortable', 'driving', 'experience', 'urban', 'long-distance', 'competitive', 'emphasizing', 'product', 'quality', 'performance']
        text_lower = text.lower()
        if any(word in text_lower for word in description_words):
            return False
        
        # Look for specific car model patterns
        car_model_patterns = ['series', 'x1', 'x2', 'x3', 'x5', 'x6', 'x7', 'm1', 'm2', 'm3', 'm4', 'm5', 'i4', 'i8', 'gt', 'rs', 'sport', 'touring', 'cruiser', 'glanza', 'hyryder', 'innova', 'fortuner', 'camry', 'land cruiser', 'vellfire', 'hilux', 'zr-v', 'amaze', 'elevate', 'city', 'cr-v', 'super', 'prelude', 'alpha']
        if any(pattern in text_lower for pattern in car_model_patterns):
            return True
        
        # Very short text with brand names
        if len(text) < 25 and any(word in text_lower for word in ['toyota', 'honda', 'bmw', 'mg']):
            return True
            
        return False

    def _get_prices_from_config(self):
        car_prices = self.page.locator(configReader.readConfig("locators", "carPrice_XPATH"))
        if car_prices.count() > 0:
            car_prices.first.wait_for(state="visible", timeout=3000)
            return [car_prices.nth(i).inner_text().strip() for i in range(min(car_prices.count(), 10))]
        return []

    def _get_prices_from_text(self):
        # Look for elements containing "price" or "₹" or "Rs"
        try:
            price_elements = self.page.locator("//*[contains(text(), 'price') or contains(text(), '₹') or contains(text(), 'Rs')]")
            if price_elements.count() > 0:
                prices = []
                for elem in price_elements.all()[:10]:
                    text = elem.inner_text().strip()
                    if text and self._is_likely_price(text):
                        prices.append(text)
                return prices
        except Exception as e:
            log.logger.debug(f"Price text search failed: {str(e)}")
        return []

    def _get_prices_from_currency(self):
        # Look for elements with currency symbols
        try:
            currency_elements = self.page.locator("//*[contains(text(), '₹') or contains(text(), 'Rs') or contains(text(), '$')]")
            if currency_elements.count() > 0:
                prices = []
                for elem in currency_elements.all()[:10]:
                    text = elem.inner_text().strip()
                    if text and self._is_likely_price(text):
                        prices.append(text)
                return prices
        except Exception as e:
            log.logger.debug(f"Currency search failed: {str(e)}")
        return []

    def _is_likely_price(self, text):
        """Check if text is likely a price vs other content"""
        # Exclude JSON schema data
        if text.startswith('{') or text.startswith('"@context"') or 'schema.org' in text:
            return False
        
        # Exclude very long texts
        if len(text) > 50:
            return False
        
        # Look for price patterns
        price_patterns = [
            r'₹\s*\d+\.?\d*\s*(?:Lakh|Cr|Lakhs|Crore)?',
            r'Rs\.\s*\d+\.?\d*\s*(?:Lakh|Cr|Lakhs|Crore)?',
            r'\$\s*\d+\.?\d*',
            r'\d+\.?\d*\s*(?:Lakh|Cr|Lakhs|Crore)'
        ]
        
        import re
        for pattern in price_patterns:
            if re.search(pattern, text):
                return True
        
        return False