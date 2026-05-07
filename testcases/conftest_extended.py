import allure
import pytest
from allure_commons.types import AttachmentType
import logging
from typing import Dict, Any
from playwright.sync_api import sync_playwright
from utilities import configReader
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)

@pytest.fixture(params=["chrome"], scope="function")
def browser_extended(request):
    """Extended browser fixture with additional capabilities"""
    browser_type = request.param

    with sync_playwright() as p:
        if browser_type == "chrome":
            browser = p.chromium.launch(
                headless=False,
                args=['--disable-web-security', '--disable-features=VizDisplayCompositor']
            )
        elif browser_type == "firefox":
            browser = p.firefox.launch(headless=False)
        else:
            raise ValueError(f"Unsupported browser : {browser_type}")
        yield browser
        browser.close()

@pytest.fixture(scope="function")
def page_extended(browser_extended):
    """Extended page fixture with enhanced tracing and monitoring"""
    context = browser_extended.new_context(
        record_video_dir="videos/",
        viewport={"width": 1920, "height": 1080}
    )
    
    context.tracing.start(
        screenshots=True, 
        snapshots=True, 
        sources=True
    )
    
    page = context.new_page()
    
    page.on("console", lambda msg: log.logger.info(f"Console: {msg.text}"))
    page.on("pageerror", lambda error: log.logger.error(f"Page Error: {error}"))
    
    yield page
    
    page.wait_for_timeout(2000)
    context.tracing.stop(path="trace_extended.zip")
    page.close()
    context.close()

@pytest.fixture()
def log_on_failure_extended(request, page_extended):
    """Enhanced failure logging with detailed information"""
    yield
    item = request.node
    if item.rep_call.failed:
        try:
            screenshot_path = f"screenshot/failure_{item.name}.png"
            allure.attach(
                page_extended.screenshot(path=screenshot_path, full_page=True), 
                name="failure_screenshot",
                attachment_type=AttachmentType.PNG
            )
            
            page_html = page_extended.content()
            allure.attach(
                page_html, 
                name="page_html",
                attachment_type=AttachmentType.TEXT
            )
            
            console_logs = page_extended.evaluate("() => console.log")
            allure.attach(
                str(console_logs), 
                name="console_logs",
                attachment_type=AttachmentType.TEXT
            )
            
        except Exception as e:
            log.logger.error(f"Failed to capture failure details: {str(e)}")

@pytest.fixture()
def performance_monitor():
    """Performance monitoring fixture"""
    start_time = None
    metrics = {}
    
    def start():
        nonlocal start_time
        import time
        start_time = time.time()
        log.logger.info("Performance monitoring started")
    
    def stop():
        nonlocal start_time
        if start_time:
            import time
            duration = time.time() - start_time
            metrics["duration"] = duration
            log.logger.info(f"Performance monitoring stopped: {duration:.2f}s")
            return metrics
        return None
    
    yield {"start": start, "stop": stop}

@pytest.fixture()
def data_validator():
    """Data validation fixture"""
    validation_results = []
    
    def validate(data, rules: Dict[str, Any]):
        results = []
        for field, rule in rules.items():
            try:
                value = data.get(field)
                if rule.get("required", False) and not value:
                    results.append(f"Missing required field: {field}")
                    continue
                
                if "min_length" in rule and len(str(value)) < rule["min_length"]:
                    results.append(f"Field {field} too short: {len(str(value))} < {rule['min_length']}")
                
                if "max_length" in rule and len(str(value)) > rule["max_length"]:
                    results.append(f"Field {field} too long: {len(str(value))} > {rule['max_length']}")
                
                if "pattern" in rule and not rule["pattern"].match(str(value)):
                    results.append(f"Field {field} doesn't match pattern")
                    
            except Exception as e:
                results.append(f"Error validating {field}: {str(e)}")
        
        validation_results.extend(results)
        return len(results) == 0
    
    def get_results():
        return validation_results.copy()
    
    yield {"validate": validate, "get_results": get_results}

@pytest.fixture()
def retry_handler():
    """Retry mechanism fixture for flaky tests"""
    retry_attempts = 0
    max_retries = 3
    
    def execute_with_retry(func, *args, **kwargs):
        nonlocal retry_attempts
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                retry_attempts = attempt + 1
                log.logger.info(f"Executing attempt {attempt + 1}/{max_retries}")
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                log.logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2 ** attempt)
        
        raise last_exception
    
    def get_attempt_count():
        return retry_attempts
    
    yield {"execute": execute_with_retry, "get_attempts": get_attempt_count}

@pytest.fixture()
def network_monitor():
    """Network monitoring fixture"""
    network_requests = []
    network_responses = []
    
    def handle_request(request):
        network_requests.append({
            "url": request.url,
            "method": request.method,
            "headers": request.headers
        })
    
    def handle_response(response):
        network_responses.append({
            "url": response.url,
            "status": response.status,
            "headers": response.headers
        })
    
    def start_monitoring(page):
        page.on("request", handle_request)
        page.on("response", handle_response)
    
    def stop_monitoring(page):
        page.remove_listener("request", handle_request)
        page.remove_listener("response", handle_response)
    
    def get_network_data():
        return {
            "requests": network_requests.copy(),
            "responses": network_responses.copy()
        }
    
    yield {"start": start_monitoring, "stop": stop_monitoring, "get_data": get_network_data}

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test execution details"""
    outcome = yield
    rep = outcome.get_result()
    
    setattr(item, "rep_" + rep.when, rep)
    
    if rep.when == "call" and rep.failed:
        log.logger.error(f"Test {item.name} failed: {rep.longrepr}")

@pytest.fixture(scope="session", autouse=True)
def test_session_setup():
    """Session-level setup and teardown"""
    log.logger.info("Test session started")
    yield
    log.logger.info("Test session completed")
