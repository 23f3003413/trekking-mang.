
import csv
import html
import io
from datetime import date, timedelta

from sqlalchemy import func, distinct, desc

from app import celery
from models import User, Trek, Booking
from extensions import db
from email_service import send_email


@celery.task(name="tasks.send_trek_reminders")
def send_trek_reminders():

    tomorrow = date.today() + timedelta(days=1)

    bookings = Booking.query.join(Trek).join(User).filter(
        Booking.booking_status == "Booked",
        Trek.start_date == tomorrow,
        User.is_active == True
    ).all()

    sent_count = 0

    for booking in bookings:
        user = booking.user
        trek = booking.trek

        subject = f"Reminder: Your trek - {trek.name}"

        body = f"""
Hello {user.name},

This is a reminder about your upcoming trek.

Trek: {trek.name}
Location: {trek.location}
Start Date: {trek.start_date}

Please prepare for your trek and arrive on time.

Regards,
Trekking Management Team
"""

        try:
            send_email(user.email, subject, body)
            sent_count += 1
        except Exception as error:
            print(f"Email failed for {user.email}: {error}")

    return {
        "message": "Trek reminders processed",
        "emails_sent": sent_count
    }


@celery.task(name="tasks.generate_monthly_report")
def generate_monthly_report():

    today = date.today()
    this_month_start = today.replace(day=1)
    previous_month_end = this_month_start - timedelta(days=1)
    previous_month_start = previous_month_end.replace(day=1)

    treks = Trek.query.filter(
        Trek.progress == "Completed",
        Trek.end_date >= previous_month_start,
        Trek.end_date < this_month_start
    ).all()

    trek_ids = [trek.id for trek in treks]

    if trek_ids:
        participants = db.session.query(
            func.count(distinct(Booking.user_id))
        ).filter(
            Booking.trek_id.in_(trek_ids),
            Booking.booking_status == "Completed"
        ).scalar()
    else:
        participants = 0

    popular_treks = []

    if trek_ids:
        popular_treks = db.session.query(
            Trek.name,
            Trek.location,
            func.count(Booking.id).label("participants")
        ).join(Booking).filter(
            Trek.id.in_(trek_ids),
            Booking.booking_status == "Completed"
        ).group_by(
            Trek.id
        ).order_by(
            desc("participants")
        ).limit(5).all()

    admins = User.query.filter_by(
        role="Admin",
        is_active=True
    ).all()

    period = previous_month_start.strftime("%B %Y")
    trek_rows = ""

    for name, location, count in popular_treks:
        trek_rows += f"""
        <tr>
            <td>{html.escape(name)}</td>
            <td>{html.escape(location)}</td>
            <td>{count}</td>
        </tr>
        """

    if not trek_rows:
        trek_rows = "<tr><td colspan='3'>No completed treks</td></tr>"

    html_body = f"""
    <html>
    <body>
        <h2>Monthly Trekking Activity Report</h2>
        <p>Report Period: <b>{period}</b></p>
        <h3>Summary</h3>
        <p>Total Treks Conducted: {len(treks)}</p>
        <p>Total Participants: {participants}</p>
        <h3>Popular Treks</h3>
        <table border="1" cellpadding="8">
            <tr>
                <th>Trek Name</th>
                <th>Location</th>
                <th>Participants</th>
            </tr>
            {trek_rows}
        </table>
    </body>
    </html>
    """

    text_body = (
        f"Monthly Trekking Activity Report - {period}\n"
        f"Total Treks Conducted: {len(treks)}\n"
        f"Total Participants: {participants}"
    )

    sent_count = 0

    for admin in admins:
        try:
            send_email(
                admin.email,
                f"Monthly Trekking Report - {period}",
                text_body,
                html_body
            )
            sent_count += 1
        except Exception as error:
            print(f"Report email failed for {admin.email}: {error}")

    return {
        "message": "Monthly report processed",
        "treks_conducted": len(treks),
        "participants": participants,
        "admin_emails_sent": sent_count
    }


@celery.task(name="tasks.export_booking_history")
def export_booking_history(user_id, user_email):

    bookings = Booking.query.filter_by(
        user_id=user_id
    ).order_by(
        Booking.booking_date.desc()
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "User ID",
        "Trek Name",
        "Location",
        "Booking Status",
        "Booking Date",
        "Trek Start Date",
        "Trek End Date"
    ])

    for booking in bookings:
        trek = booking.trek

        writer.writerow([
            user_id,
            trek.name,
            trek.location,
            booking.booking_status,
            booking.booking_date.isoformat() if booking.booking_date else "",
            trek.start_date.isoformat() if trek.start_date else "",
            trek.end_date.isoformat() if trek.end_date else ""
        ])

    csv_content = output.getvalue()
    output.close()

    send_email(
        user_email,
        "Your Trekking Booking History Export",
        "Your booking history CSV export is ready. Please find it attached.",
        attachment_content=csv_content,
        attachment_name="booking_history.csv"
    )

    return {
        "message": "Booking history exported and emailed",
        "user_id": user_id,
        "bookings_exported": len(bookings)
    }
