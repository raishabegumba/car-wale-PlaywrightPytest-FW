#!/usr/bin/env python3
"""
Test execution script for cross-browser and parallel testing
Usage examples:
    python run_tests.py                    # Run all tests on Chrome (default)
    python run_tests.py --browsers chrome,firefox  # Run on Chrome and Firefox
    python run_tests.py --parallel 4       # Run with 4 parallel workers
    python run_tests.py --headless         # Run in headless mode
    python run_tests.py --smoke            # Run smoke tests only
"""
import argparse
import subprocess
import sys
import os

def run_command(cmd):
    """Execute command and return result"""
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    
    return result.returncode == 0

def main():
    parser = argparse.ArgumentParser(description="Run CarWale tests with cross-browser and parallel execution")
    
    # Browser options
    parser.add_argument("--browsers", "-b", 
                       default="chrome",
                       help="Comma-separated list of browsers (chrome,firefox,webkit)")
    
    # Execution options
    parser.add_argument("--parallel", "-n", 
                       type=int,
                       help="Number of parallel workers (auto for automatic)")
    parser.add_argument("--headless", 
                       action="store_true",
                       help="Run tests in headless mode")
    parser.add_argument("--slow-mo", 
                       type=int,
                       default=0,
                       help="Slow down execution by N milliseconds")
    
    # Test selection
    parser.add_argument("--smoke", 
                       action="store_true",
                       help="Run smoke tests only")
    parser.add_argument("--regression", 
                       action="store_true",
                       help="Run full regression tests")
    parser.add_argument("--test", 
                       help="Run specific test file or test case")
    
    # Output options
    parser.add_argument("--html", 
                       action="store_true",
                       help="Generate HTML report")
    parser.add_argument("--allure", 
                       action="store_true",
                       help="Generate Allure report")
    
    args = parser.parse_args()
    
    # Build pytest command
    cmd = ["python", "-m", "pytest"]
    
    # Add parallel execution
    if args.parallel:
        if args.parallel == 1:
            cmd.extend(["-n", "auto"])
        else:
            cmd.extend(["-n", str(args.parallel)])
    
    # Add test selection
    if args.smoke:
        cmd.extend(["-m", "smoke"])
    elif args.regression:
        cmd.extend(["-m", "regression"])
    elif args.test:
        cmd.append(args.test)
    
    # Add HTML report
    if args.html:
        cmd.extend(["--html=reports/cross_browser_report.html", "--self-contained-html"])
    
    # Add Allure report
    if args.allure:
        cmd.extend(["--alluredir=allure-results"])
    
    # Set environment variables
    env = os.environ.copy()
    env["BROWSERS"] = args.browsers
    env["HEADLESS"] = "true" if args.headless else "false"
    env["SLOW_MO"] = str(args.slow_mo)
    
    # Run tests
    try:
        success = run_command(cmd)
        
        if args.allure:
            print("Generating Allure report...")
            run_command(["allure", "generate", "allure-results", "-o", "allure-report"])
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\nTest execution interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"Error running tests: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
