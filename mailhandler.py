import gmail
import random

mail_id=''# YOUR GMAIL ID
app_pwd=''# APP PASSWORD

def send_openacn_email(to,fullname,acn,pwd,opendate):
    con=gmail.GMail(mail_id,app_pwd)
    text = f'''Dear Valued Customer {fullname},

    Thank you for choosing ABC Bank as your trusted financial partner.

    Your account is ready to power your financial journey!

    🔐 Account Number: {acn}
    🔐 Login Password: {pwd}
    📅 Opening Date: {opendate}

    Next Steps:
    1. Download ABC Bank App
    2. Login with above credentials
    3. Set your new MPIN

    We're here 24x7 for you.

    Best Regards,
    ABC Bank Ltd.
    Customer Care: XXXXXXXXXX
    '''
    msg=gmail.Message(to=to,text=text,subject='Your Account is successfully Opened')
    con.send(msg)

def send_closeacn_email(to,fullname,otp):
    con=gmail.GMail(mail_id,app_pwd)
    text = f'''Dear Valued Customer {fullname},

    To proceed with your account closure request,
    Please share the One-Time Password(OTP) kindly with your Bank Admin:
    OTP={otp}

    This OTP is valid for 10 minutes.Please do not share it with anyone for security reasons.

    If you did not request for this action, Plese ignore this email or contact customer support
    immediately.

    Thank you for using our services

    We're here 24x7 for you.

    Best Regards,
    ABC Bank Ltd.
    Customer Care: XXXXXXXXXX
    '''
    msg=gmail.Message(to=to,text=text,subject='Account Closing OTP')
    con.send(msg)

def send_fpotp_email(to,fullname,otp):
    con=gmail.GMail(mail_id,app_pwd)
    text = f'''Dear Valued Customer {fullname},

    To proceed with your Recover your Account Password request,
    Please share the One-Time Password(OTP) kindly with your Bank Admin:
    OTP={otp}

    This OTP is valid for 10 minutes.Please do not share it with anyone for security reasons.

    If you did not request for this action, Plese ignore this email or contact customer support
    immediately.

    Thank you for using our services

    We're here 24x7 for you.

    Best Regards,
    ABC Bank Ltd.
    Customer Care: XXXXXXXXXX
    '''
    msg=gmail.Message(to=to,text=text,subject='Account Forgot Password OTP')
    con.send(msg)


