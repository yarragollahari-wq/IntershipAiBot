#!/bin/bash

# Exit on error
set -e

# Create and activate virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo " Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    
    # Upgrade pip and install dependencies
    echo " Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Install Playwright browsers
    echo " Installing Playwright browsers..."
    playwright install
else
    source venv/bin/activate
fi

# Create necessary directories
echo " Setting up directories..."
mkdir -p data/exports logs/test_results

# Install Playwright Python package if not already installed
echo " Verifying Playwright installation..."
pip install playwright > /dev/null

# Run the test script
echo " Starting test script..."
python test_scraper.py

# Check if test completed successfully
if [ $? -eq 0 ]; then
    echo -e "\n Test completed successfully!"
    echo -e "\n Results:"
    echo "- Log file: test_scraper.log"
    echo "- Results directory: data/exports/"
    echo -e "\nNext steps:"
    echo "1. Review the test results in the files above"
    echo "2. Check for any errors or warnings in the logs"
    echo "3. Once verified, you can run the full scraper with: python run_automation.py"
else
    echo -e "\n Test failed. Check test_scraper.log for details."
    exit 1
fi
