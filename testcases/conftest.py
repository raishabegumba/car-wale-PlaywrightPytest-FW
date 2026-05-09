import allure
import pytest
import os
from allure_commons.types import AttachmentType
from playwright.sync_api import sync_playwright
from utilities import configReader

def get_browser_types():
    """Get browser types from environment or default to all supported browsers"""
    browser_env = os.getenv("BROWSERS", "chrome,firefox").lower()
    browsers = [b.strip() for b in browser_env.split(",")]
    supported_browsers = ["chrome", "firefox", "webkit"]
    
    # Filter to only supported browsers
    return [b for b in browsers if b in supported_browsers]

# Debug function to verify browser selection
def debug_browser_selection():
    """Debug browser selection process"""
    browser_env = os.getenv("BROWSERS", "chrome").lower()
    browsers = [b.strip() for b in browser_env.split(",")]
    selected = get_browser_types()
    print(f"Environment BROWSERS: {browser_env}")
    print(f"Parsed browsers: {browsers}")
    print(f"Selected browsers: {selected}")
    return selected

@pytest.fixture(params=get_browser_types(), scope="function")
def browser(request):
    """Cross-browser fixture with configurable browser types"""
    browser_type = request.param
    
    with sync_playwright() as p:
        # Browser-specific launch options
        launch_options = {
            "headless": os.getenv("HEADLESS", "false").lower() == "true",
            "slow_mo": int(os.getenv("SLOW_MO", "0"))
        }
        
        if browser_type == "chrome":
            browser = p.chromium.launch(**launch_options)
        elif browser_type == "firefox":
            browser = p.firefox.launch(**launch_options)
        elif browser_type == "webkit":
            browser = p.webkit.launch(**launch_options)
        else:
            raise ValueError(f"Unsupported browser: {browser_type}")
            
        yield browser
        browser.close()

@pytest.fixture(autouse=True)
def setup_function(page):
    page.goto(configReader.readConfig("basic info","testsiteurl"))

@pytest.fixture(scope="function")
def page(browser):
    """Page fixture with parallel execution support"""
    # Browser-specific context options
    context_options = {
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
        "accept_downloads": True,
        "java_script_enabled": True
    }
    
    # Firefox-specific optimizations
    if browser.browser_type == "firefox":
        context_options.update({
            "firefox_user_prefs": {
                "dom.max_script_run_time": 30,
                "network.http.timeout": 60,
                "security.fileuri.strict_origin_policy": False
            }
        })
    
    # Add video recording only when not in parallel mode
    if not os.getenv("PYTEST_XDIST_WORKER"):
        context_options["record_video_dir"] = "videos/"
    
    context = browser.new_context(**context_options)
    
    # Start tracing only when not in parallel mode to avoid conflicts
    if not os.getenv("PYTEST_XDIST_WORKER"):
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
    
    page = context.new_page()
    
    yield page
    
    page.wait_for_timeout(2000)
    
    # Stop tracing only when not in parallel mode
    if not os.getenv("PYTEST_XDIST_WORKER"):
        context.tracing.stop(path="trace.zip")
    
    page.close()
    context.close()

@pytest.fixture()
def log_on_failure(request, page):
    """Enhanced failure logging with parallel execution support"""
    yield
    item = request.node
    worker_id = os.getenv("PYTEST_XDIST_WORKER", "master")
    browser_type = request.node.callspec.params.get('browser', 'chrome')
    
    if hasattr(item, 'rep_call') and item.rep_call and item.rep_call.failed:
        try:
            # Create worker-specific screenshot path
            screenshot_path = f"screenshot/failure_{item.name}_{browser_type}_{worker_id}.png"
            allure.attach(
                page.screenshot(path=screenshot_path, full_page=True), 
                name=f"failure_screenshot_{browser_type}_{worker_id}",
                attachment_type=AttachmentType.PNG
            )
            
            # Attach HTML content for debugging
            page_html = page.content()
            allure.attach(
                page_html, 
                name=f"page_html_{browser_type}_{worker_id}",
                attachment_type=AttachmentType.TEXT
            )
            
        except Exception as e:
            print(f"Failed to capture failure details for {browser_type}_{worker_id}: {str(e)}")
    
    elif hasattr(item, 'rep_setup') and item.rep_setup and item.rep_setup.failed:
        try:
            screenshot_path = f"screenshot/setup_failure_{item.name}_{browser_type}_{worker_id}.png"
            allure.attach(
                page.screenshot(path=screenshot_path, full_page=True), 
                name=f"setup_failure_screenshot_{browser_type}_{worker_id}",
                attachment_type=AttachmentType.PNG
            )
        except Exception as e:
            print(f"Failed to capture setup failure details for {browser_type}_{worker_id}: {str(e)}")
