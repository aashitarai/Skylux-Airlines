"""Realistic boarding pass PDF generator using ReportLab."""
import io
import random
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


def generate_boarding_pass(
    passenger_name: str,
    flight_number: str,
    airline: str,
    origin: str,
    destination: str,
    departure_time: datetime,
    arrival_time: datetime,
    seat: str,
    travel_class: str,
    gate: str,
    terminal: str,
    distance_km: float,
) -> bytes:
    """Generate a realistic-looking boarding pass PDF and return as bytes."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Colors
    navy = colors.Color(0.06, 0.09, 0.16)
    gold = colors.Color(0.83, 0.69, 0.22)
    gold_light = colors.Color(0.93, 0.85, 0.55)
    off_white = colors.Color(0.96, 0.96, 0.98)
    dark_text = colors.Color(0.15, 0.15, 0.20)
    light_text = colors.Color(0.55, 0.55, 0.60)

    # ─── Background ─────────────────────────────────────────────────────────
    c.setFillColor(navy)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # ─── Header Strip ───────────────────────────────────────────────────────
    c.setFillColor(gold)
    c.rect(0, height - 110, width, 110, fill=1, stroke=0)

    # SkyLux branding
    c.setFillColor(navy)
    c.setFont("Helvetica-Bold", 32)
    c.drawString(60, height - 65, "✈  SKYLUX AIRLINES")

    c.setFillColor(off_white)
    c.setFont("Helvetica", 10)
    c.drawString(60, height - 85, "PREMIUM BOARDING PASS")

    # Class badge on header
    class_colors = {
        "First": colors.Color(0.8, 0.2, 0.2),
        "Business": colors.Color(0.9, 0.5, 0.1),
        "Premium Economy": colors.Color(0.9, 0.75, 0.1),
        "Economy": colors.Color(0.2, 0.5, 0.8),
    }
    cc = class_colors.get(travel_class, colors.Color(0.5, 0.5, 0.5))
    c.setFillColor(cc)
    c.roundRect(width - 180, height - 85, 130, 40, 8, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width - 115, height - 72, travel_class.upper())

    # ─── Main Ticket Area ───────────────────────────────────────────────────
    ticket_top = height - 140
    ticket_height = 380
    c.setFillColor(off_white)
    c.roundRect(40, ticket_top - ticket_height, width - 80, ticket_height, 16, fill=1, stroke=0)

    # Gold accent line
    c.setFillColor(gold)
    c.rect(40, ticket_top - 4, width - 80, 4, fill=1, stroke=0)

    # ─── Left Side: Passenger & Flight Info ─────────────────────────────────
    left_x = 70
    col_y = ticket_top - 50

    # Labels + Values helper
    def draw_label_value(x, y, label, value, label_size=9, value_size=18, value_bold=True):
        c.setFillColor(light_text)
        c.setFont("Helvetica", label_size)
        c.drawString(x, y, label.upper())
        c.setFillColor(dark_text)
        font = "Helvetica-Bold" if value_bold else "Helvetica"
        c.setFont(font, value_size)
        c.drawString(x, y - 22, str(value))

    draw_label_value(left_x, col_y, "Passenger", passenger_name)
    draw_label_value(left_x, col_y - 70, "Flight", f"{flight_number}")
    draw_label_value(left_x, col_y - 140, "Date", departure_time.strftime("%d %b %Y"))
    draw_label_value(left_x, col_y - 210, "Airline", airline)

    # ─── Center: Route Visual ───────────────────────────────────────────────
    center_x = width / 2
    route_y = ticket_top - 160

    c.setFillColor(dark_text)
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(center_x - 80, route_y, origin[:3].upper())
    c.drawCentredString(center_x + 80, route_y, destination[:3].upper())

    # Flight path line
    c.setStrokeColor(gold)
    c.setLineWidth(3)
    c.line(center_x - 40, route_y + 10, center_x + 40, route_y + 10)

    # Airplane icon
    c.setFillColor(gold)
    c.drawCentredString(center_x, route_y + 18, "✈")

    # Times
    c.setFillColor(light_text)
    c.setFont("Helvetica", 10)
    c.drawCentredString(center_x - 80, route_y - 25, f"Departs {departure_time.strftime('%H:%M')}")
    c.drawCentredString(center_x + 80, route_y - 25, f"Arrives {arrival_time.strftime('%H:%M')}")

    # ─── Right Side: Gate, Seat, Terminal ───────────────────────────────────
    right_x = width - 200

    # Big SEAT
    c.setFillColor(navy)
    c.roundRect(right_x - 10, ticket_top - 100, 170, 90, 10, fill=1, stroke=0)
    c.setFillColor(gold_light)
    c.setFont("Helvetica", 10)
    c.drawCentredString(right_x + 75, ticket_top - 35, "SEAT")
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 42)
    c.drawCentredString(right_x + 75, ticket_top - 75, seat)

    draw_label_value(right_x, ticket_top - 140, "Gate", gate, value_size=22)
    draw_label_value(right_x, ticket_top - 210, "Terminal", terminal, value_size=18)

    # ─── Boarding Time ──────────────────────────────────────────────────────
    boarding = departure_time - __import__('datetime').timedelta(minutes=45)
    c.setFillColor(gold)
    c.roundRect(40, ticket_top - ticket_height + 20, width - 80, 50, 0, fill=1, stroke=0)
    c.setFillColor(navy)
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(width / 2, ticket_top - ticket_height + 42,
                        f"BOARDING BEGINS AT {boarding.strftime('%H:%M')}  —  PLEASE BE AT GATE 30 MINUTES BEFORE DEPARTURE")

    # ─── Bottom Details Bar ─────────────────────────────────────────────────
    bottom_y = ticket_top - ticket_height - 30
    c.setFillColor(off_white)
    c.roundRect(40, bottom_y - 80, width - 80, 80, 12, fill=1, stroke=0)

    details = [
        ("Distance", f"{distance_km:,.0f} km"),
        ("Boarding", boarding.strftime("%H:%M")),
        ("Class", travel_class),
        ("Booking Ref", f"SKY{random.randint(100000, 999999)}"),
    ]
    spacing = (width - 120) / len(details)
    for i, (label, val) in enumerate(details):
        x = 70 + i * spacing
        c.setFillColor(light_text)
        c.setFont("Helvetica", 9)
        c.drawString(x, bottom_y - 25, label.upper())
        c.setFillColor(dark_text)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(x, bottom_y - 45, val)

    # ─── Mock Barcode ───────────────────────────────────────────────────────
    barcode_y = bottom_y - 130
    c.setFillColor(off_white)
    c.roundRect(40, barcode_y - 50, width - 80, 70, 8, fill=1, stroke=0)

    # Draw barcode lines
    c.setStrokeColor(dark_text)
    x_pos = 60
    for _ in range(60):
        bar_w = random.choice([1, 2, 3, 1, 2, 4, 1, 2])
        c.setLineWidth(bar_w)
        c.line(x_pos, barcode_y - 40, x_pos, barcode_y - 5)
        x_pos += bar_w + random.choice([1, 2, 1, 2, 1])

    c.setFillColor(light_text)
    c.setFont("Helvetica", 8)
    c.drawCentredString(width / 2, barcode_y - 48, "* SCAN AT GATE *")

    # ─── Footer ─────────────────────────────────────────────────────────────
    c.setFillColor(gold_light)
    c.setFont("Helvetica", 9)
    c.drawCentredString(width / 2, 40,
                        "Thank you for flying SkyLux Airlines · www.skylux.com · Premium Travel, Personalized.")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()

