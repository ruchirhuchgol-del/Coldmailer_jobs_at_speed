#!/usr/bin/env python3
"""
Test runner for the Cold Mailer application.
This script runs all unit tests and provides a summary of results.
"""

import unittest
import sys
import os

# Add the project root and tests directory to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tests_dir = os.path.join(project_root, 'tests')
sys.path.insert(0, project_root)
sys.path.insert(0, tests_dir)

def run_tests():
    """Discover and run all tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = loader.discover(tests_dir, pattern='test_*.py')
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return exit code based on test results
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    exit_code = run_tests()
    sys.exit(exit_code)