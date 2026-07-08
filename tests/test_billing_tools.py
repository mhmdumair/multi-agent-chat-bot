import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.billing_tools import (
    get_customer_profile,
    check_balances_and_loans,
    view_subscription_history,
    view_auto_renew_failures
)

def run_tests():
    test_phone = "0777123456"
    print(f"Testing Billing Tools for phone: {test_phone}\n")
    print("-" * 50)
    
    print("1. get_customer_profile:")
    print(get_customer_profile(test_phone))
    print("-" * 50)
    
    print("2. check_balances_and_loans:")
    print(check_balances_and_loans(test_phone))
    print("-" * 50)
    
    print("3. view_subscription_history:")
    print(view_subscription_history(test_phone))
    print("-" * 50)
    
    print("4. view_auto_renew_failures:")
    print(view_auto_renew_failures(test_phone))
    print("-" * 50)

if __name__ == "__main__":
    run_tests()
