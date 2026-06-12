VALID_PAYMENT_METHODS = {"card", "upi", "cod", "netbanking"}

def is_valid_mobile(mobile: str) -> bool:
    return mobile.isdigit() and 10 <= len(mobile) <= 15
