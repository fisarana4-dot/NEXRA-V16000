import re, socket
def verify_email(email):
    if not isinstance(email, str): return "REJECTED"
    email = email.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email): return "REJECTED"
    domain = email.rsplit("@", 1)[1].lower()
    try: socket.gethostbyname(domain)
    except OSError: return "DOMAIN_UNRESOLVED"
    return "DOMAIN_RESOLVED"
