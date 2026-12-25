import os,smtplib
h,p=os.environ["SMTP_HOST"],int(os.environ["SMTP_PORT"])
s=smtplib.SMTP(h,p,timeout=15);s.starttls()
s.login(os.environ["SMTP_USER"],os.environ["SMTP_PASS"])
s.quit();print("AUTH_OK")
