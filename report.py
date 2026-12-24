"""HTML and PDF report generation."""
from html import escape
from xml.sax.saxutils import escape as xml_escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_LEFT

def make_report(target, rows, mode, day):
    target.mkdir(parents=True, exist_ok=True)
    label = "DEMO / FICTIONAL DATA" if mode=="demo" else "LIVE / PASSIVE OBSERVATIONS"
    disclaimer = "Possible indicators only. Manually confirm findings before acting. Drafts are not sent."
    attribution = "Data: fictional fixtures." if mode=="demo" else "Data: © OpenStreetMap contributors | openstreetmap.org/copyright | ODbL."
    html_rows=[]
    for b in rows:
        vals=[b["name"],b["website"] or "Not listed",", ".join(b["issues"]) or "None detected", " ".join(b["notes"])]
        html_rows.append("<tr>"+"".join("<td style='padding:10px;border-bottom:1px solid #dfe4ea'>"+escape(x)+"</td>" for x in vals)+"</tr>")
    (target/"leads_report.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Daily audit report</title><body style="font-family:Arial,sans-serif;color:#172026;margin:24px"><p style="color:#18764b;font-weight:bold">buildsbydude / {label}</p><h1>Daily business audit</h1><p>{day} | {len(rows)} records</p><p>{disclaimer}</p><table style="width:100%;border-collapse:collapse;text-align:left"><thead style="background:#172026;color:white"><tr><th>Business</th><th>Website</th><th>Possible flags</th><th>Notes</th></tr></thead><tbody>{''.join(html_rows)}</tbody></table><p>{attribution}</p><p>Drafts are included in the local CSV/JSON, not emailed to prospects.</p></body></html>""",encoding="utf-8")
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BodySmall",fontName="Helvetica",fontSize=9,leading=12,textColor=colors.HexColor("#263238"),wordWrap="CJK"))
    styles.add(ParagraphStyle(name="WhiteHeader",fontName="Helvetica-Bold",fontSize=9,leading=12,textColor=colors.white))
    styles.add(ParagraphStyle(name="Kicker",fontName="Helvetica-Bold",fontSize=10,leading=14,textColor=colors.HexColor("#18764B")))
    def para(value,style="BodySmall"):
        # Core PDF fonts lack broad Unicode coverage; preserve full text in HTML/CSV.
        value=str(value).encode("cp1252","replace").decode("cp1252")
        return Paragraph(xml_escape(value).replace("\n","<br/>"),styles[style])
    elements=[para("buildsbydude  /  "+label,"Kicker"),Paragraph("Daily business audit",styles["Title"]),para(f"{day}  |  {len(rows)} records"),Spacer(1,10),para(disclaimer),Spacer(1,12)]
    data=[[para(x,"WhiteHeader") for x in ("Business","Website","Possible flags","Notes")]]
    for b in rows:
        data.append([para(x) for x in [b["name"],b["website"] or "Not listed","\n".join(b["issues"]) or "None detected"," ".join(b["notes"])]])
    if len(data)==1:
        data.append([para("No records"),para("-"),para("-"),para("-")])
    table=Table(data,colWidths=[107,113,115,128],repeatRows=1,hAlign="LEFT")
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#172026")),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#F0F5F3"),colors.white]),("BOTTOMPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),8)]))
    elements.extend([table,Spacer(1,12),para(attribution),para("Drafts are in the local CSV/JSON; no prospect messages are sent.")])
    SimpleDocTemplate(str(target/"leads_report.pdf"),pagesize=A4,rightMargin=56,leftMargin=56,topMargin=48,bottomMargin=48,title="buildsbydude - Daily business audit").build(elements)
