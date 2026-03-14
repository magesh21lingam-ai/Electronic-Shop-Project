from django.template.loader import get_template
from xhtml2pdf import pisa
from io import BytesIO


def generate_invoice_pdf(invoice):

    template = get_template("billing/invoice_pdf.html")

    html = template.render({"invoice": invoice})

    result = BytesIO()

    pisa_status = pisa.CreatePDF(html, dest=result)

    if pisa_status.err:
        return None

    return result.getvalue()


import qrcode
from io import BytesIO


def generate_upi_qr(invoice):

    upi_id = "mageshmahalingam57@okaxis"   # change to your shop UPI
    shop_name = "ABC Electronics"

    amount = invoice.total

    upi_link = f"upi://pay?pa={upi_id}&pn={shop_name}&am={amount}&cu=INR"

    qr = qrcode.make(upi_link)

    buffer = BytesIO()
    qr.save(buffer, format="PNG")

    return buffer.getvalue()