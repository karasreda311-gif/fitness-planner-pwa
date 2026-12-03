# Daily and weekly reports (these functions return values, main.py prints them)
from datetime import date, timedelta
from urllib.parse import quote

from nutrition import total_eaten
from workouts import total_burned


# Eaten, remaining and burned values of one day
def daily_report(data, targets, day=None):
    day = day or date.today().isoformat()
    eaten = total_eaten(data["meals"], day)
    remaining = {key: round(targets[key] - eaten[key], 1) for key in eaten}
    return {"date": day, "eaten": eaten, "remaining": remaining,
            "burned": total_burned(data["workouts"], day)}


# Reports of the last 7 days, oldest first
def weekly_report(data, targets, end=None):
    end = end or date.today()
    return [daily_report(data, targets, (end - timedelta(days=i)).isoformat())
            for i in range(6, -1, -1)]


# One day report as plain text (used for sharing)
def report_to_text(report):
    eaten, left = report["eaten"], report["remaining"]
    return (f"Daily report {report['date']}\n"
            f"Eaten: {eaten['calories']} cal | {eaten['protein']} g protein"
            f" | {eaten['carbs']} g carbs\n"
            f"Remaining: {left['calories']} cal | {left['protein']} g protein"
            f" | {left['carbs']} g carbs\n"
            f"Burned in workouts: {report['burned']} cal")


# Weekly report (list of daily reports) as plain text
def week_to_text(reports):
    lines = ["Weekly report"]
    for report in reports:
        eaten = report["eaten"]
        lines.append(f"{report['date']} | eaten: {eaten['calories']} cal | "
                     f"protein: {eaten['protein']} g | carbs: {eaten['carbs']} g"
                     f" | burned: {report['burned']} cal")
    return "\n".join(lines)


# WhatsApp link that opens a chat with the text already written
def whatsapp_link(phone, text):
    return "https://wa.me/" + phone + "?text=" + quote(text)
