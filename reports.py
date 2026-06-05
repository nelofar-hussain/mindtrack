from fpdf import FPDF
from database import get_connection
from datetime import datetime


def generate_weekly_report():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as count FROM checkins WHERE timestamp >= date('now', '-7 days')")
    total_checkins = cursor.fetchone()['count']

    cursor.execute("SELECT AVG(mood_score) as avg FROM checkins WHERE timestamp >= date('now', '-7 days')")
    avg_mood = cursor.fetchone()['avg']
    avg_mood = round(avg_mood, 2) if avg_mood else 0

    cursor.execute("SELECT COUNT(*) as count FROM checkins WHERE mood_score <= 3 AND timestamp >= date('now', '-7 days')")
    critical_count = cursor.fetchone()['count']

    cursor.execute("SELECT sentiment_label, COUNT(*) as count FROM checkins WHERE timestamp >= date('now', '-7 days') GROUP BY sentiment_label")
    sentiments = cursor.fetchall()

    conn.close()

    pdf = FPDF()
    pdf.add_page()

    pdf.set_fill_color(124, 58, 237)
    pdf.rect(0, 0, 210, 40, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_xy(0, 10)
    pdf.cell(210, 15, "MindTrack Weekly Report", align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.set_xy(0, 27)
    pdf.cell(210, 10, "Generated: " + datetime.now().strftime('%Y-%m-%d %H:%M'), align="C")

    pdf.set_text_color(91, 33, 182)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(15, 55)
    pdf.cell(0, 10, "Weekly Summary")

    pdf.set_draw_color(167, 139, 250)
    pdf.line(15, 67, 195, 67)

    pdf.set_text_color(60, 60, 60)
    pdf.set_font("Helvetica", "", 13)
    pdf.set_xy(15, 72)
    pdf.cell(0, 10, "Total Check-ins This Week: " + str(total_checkins))
    pdf.set_xy(15, 85)
    pdf.cell(0, 10, "Average Mood Score: " + str(avg_mood) + " / 10")
    pdf.set_xy(15, 98)
    pdf.cell(0, 10, "Critical Mood Check-ins (score 1-3): " + str(critical_count))

    pdf.set_text_color(91, 33, 182)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(15, 118)
    pdf.cell(0, 10, "Sentiment Breakdown")
    pdf.line(15, 130, 195, 130)

    pdf.set_text_color(60, 60, 60)
    pdf.set_font("Helvetica", "", 13)
    y = 135
    for s in sentiments:
        pdf.set_xy(15, y)
        pdf.cell(0, 10, s['sentiment_label'].capitalize() + ": " + str(s['count']) + " entries")
        y += 13

    pdf.set_fill_color(245, 240, 255)
    pdf.rect(15, y + 10, 180, 25, 'F')
    pdf.set_text_color(91, 33, 182)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_xy(15, y + 15)
    pdf.cell(180, 10, "This report is confidential. Student data is fully anonymized.", align="C")

    filename = "mindtrack_report_" + datetime.now().strftime('%Y%m%d') + ".pdf"
    pdf.output(filename)
    return filename