from database import (
    initialize_database,
    insert_job,
    job_exists,
)
import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv
from find_postings import find_all_jobs

# Jobs will be represented as a dictionary containing the following keys:
# id
# company
# posting_date
# title
# link
# city
# country
# Note: Some keys may have to be optional depending on other apis

load_dotenv()

def send_email(jobs):
    recipients = [
        address
        for address in (
            os.getenv("RECIPIENT_EMAIL_ADDRESS_1"),
            os.getenv("RECIPIENT_EMAIL_ADDRESS_2"),
        )
        if address
    ]
    if not recipients:
        print("No email recipients configured; skipping email.")
        return

    email_address = os.getenv("EMAIL_ADDRESS", "")
    email_app_password = os.getenv("EMAIL_APP_PASSWORD", "")
    if not email_address or not email_app_password:
        print("Email credentials not configured; skipping email.")
        return

    message = EmailMessage()
    message["From"] = email_address
    message["To"] = ", ".join(recipients)

    count = len(jobs)
    message["Subject"] = f"💻 New SWE Internship{'s' if count > 1 else ''}"

    def job_value(job, key, default=""):
        return (job or {}).get(key, default)

    message_content = (
        f"New internship posting{'s' if count > 1 else ''} found! "
        "Apply ASAP to give yourself the best chances😊\n\n"
    )
    for job in jobs:
        title = job_value(job, "title", "Unknown title")
        company = job_value(job, "company", "Unknown company")
        city = job_value(job, "city", "Unknown city")
        country = job_value(job, "country", "Unknown country")
        posting_date = job_value(job, "posting_date", "Unknown date")
        link = job_value(job, "link", "")
        message_content += (
            f"{title}\n"
            f"{company}\n"
            f"{city}, {country}\n"
            f"Posting Date: {posting_date}\n"
            f"Apply Here: {link}\n\n"
        )
    message.set_content(message_content)

    job_cards = ""
    for job in jobs:
        title = job_value(job, "title", "Unknown title")
        company = job_value(job, "company", "Unknown company")
        city = job_value(job, "city", "Unknown city")
        country = job_value(job, "country", "Unknown country")
        posting_date = job_value(job, "posting_date", "Unknown date")
        link = job_value(job, "link", "")
        job_cards += f"""
        <div style="
            border: 1px solid #ddd;
            border-radius: 10px;
            padding: 18px;
            margin-bottom: 16px;
        ">
            <h2 style="margin: 0 0 6px 0; font-size: 18px;">
               {title}
            </h2>

            <p style="margin: 0 0 12px 0; color: #555;">
               <strong>{company}</strong><br>
               📍 {city}, {country}<br>
               📅 Posted {posting_date}
            </p>

            <a href="{link}"
               style="
                   display: inline-block;
                   padding: 10px 16px;
                   background: #111;
                   color: white;
                   text-decoration: none;
                   border-radius: 6px;
                   font-weight: bold;
               ">
               Apply →
            </a>
        </div>
        """

    html_content = f"""
    <html>
        <body style="
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: auto;
            padding: 20px;
            color: #111;
        ">
            <p style="color: #555; margin-top: 0; margin-bottom: 25px;">
               Found <strong>{count}</strong> new
               internship posting{'s' if count != 1 else ''}.
               Apply ASAP to give yourself the best chances 😊
            </p>

            {job_cards}

            <p style="
               color: #999;
               font-size: 12px;
               margin-top: 30px;
            ">
               Internship Monitor
            </p>
        </body>
    </html>
    """

    message.add_alternative(html_content, subtype="html")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(email_address, email_app_password)
        smtp.send_message(message)

if __name__ == '__main__':
    new_jobs = []
    initialize_database()
    all_jobs = find_all_jobs()
    print("Found the following jobs:", all_jobs)
    
    for job in all_jobs:
        job_id = (job or {}).get("id", "")
        company = (job or {}).get("company", "")
        title = (job or {}).get("title", "")
        if not job_id or not company:
            continue
        if not job_exists(job_id, company):
            # Add job to alert list and then add to db
            new_jobs.append(job)
            insert_job(job_id, company, title)
    
    if len(new_jobs) > 0:
        print("New jobs found:", len(new_jobs))
        send_email(new_jobs)
    else:
        print("No email sent")