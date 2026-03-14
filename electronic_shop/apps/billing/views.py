from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django.http import HttpResponse
from django.db.models import Sum, F
from django.utils.timezone import now

from .models import Customer, Invoice, InvoiceItem
from .serializers import CustomerSerializer, InvoiceSerializer
from .utils import generate_invoice_pdf, generate_upi_qr

from apps.products.models import Product
from apps.products.serializers import ProductSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.prefetch_related("items").all()
    serializer_class = InvoiceSerializer


    # --------------------------------
    # Invoice PDF Printing
    # --------------------------------
    @action(detail=True, methods=["get"])
    def print_invoice(self, request, pk=None):

        invoice = self.get_object()

        pdf = generate_invoice_pdf(invoice)

        response = HttpResponse(pdf, content_type="application/pdf")

        response["Content-Disposition"] = f'attachment; filename="invoice_{invoice.id}.pdf"'

        return response


    # --------------------------------
    # UPI QR Payment
    # --------------------------------
    @action(detail=True, methods=["get"])
    def payment_qr(self, request, pk=None):

        invoice = self.get_object()

        qr_image = generate_upi_qr(invoice)

        return HttpResponse(qr_image, content_type="image/png")


    # --------------------------------
    # Top Selling Products
    # --------------------------------
    @action(detail=False, methods=["get"])
    def top_products(self, request):

        top_items = (
            InvoiceItem.objects
            .values("product")
            .annotate(total_sold=Sum("quantity"))
            .order_by("-total_sold")[:5]
        )

        product_ids = [item["product"] for item in top_items]

        products = Product.objects.filter(id__in=product_ids)

        serializer = ProductSerializer(products, many=True)

        return Response(serializer.data)


    # --------------------------------
    # Top Revenue Products
    # --------------------------------
    @action(detail=False, methods=["get"])
    def top_revenue_products(self, request):

        top_items = (
            InvoiceItem.objects
            .values("product")
            .annotate(revenue=Sum(F("price") * F("quantity")))
            .order_by("-revenue")[:5]
        )

        product_ids = [item["product"] for item in top_items]

        products = Product.objects.filter(id__in=product_ids)

        serializer = ProductSerializer(products, many=True)

        return Response(serializer.data)


    # --------------------------------
    # Daily Sales Report
    # --------------------------------
    @action(detail=False, methods=["get"])
    def daily_sales(self, request):

        today = now().date()

        invoices = Invoice.objects.filter(created_at__date=today)

        total_sales = invoices.aggregate(
            total=Sum("total")
        )["total"] or 0

        invoice_count = invoices.count()

        data = {
            "date": today,
            "total_sales": total_sales,
            "total_invoices": invoice_count
        }

        return Response(data)


    # --------------------------------
    # Dashboard API
    # --------------------------------
    @action(detail=False, methods=["get"])
    def dashboard(self, request):

        today = now().date()

        # Total revenue
        total_revenue = Invoice.objects.aggregate(
            total=Sum("total")
        )["total"] or 0

        # Total invoices
        total_invoices = Invoice.objects.count()

        # Today's sales
        today_sales = Invoice.objects.filter(
            created_at__date=today
        ).aggregate(
            total=Sum("total")
        )["total"] or 0

        # Today's invoice count
        today_invoices = Invoice.objects.filter(
            created_at__date=today
        ).count()

        # Low stock products
        low_stock_products = Product.objects.filter(
            stock__lte=F("min_stock")
        ).count()

        # Top selling product
        top_product = (
            InvoiceItem.objects
            .values("product__name")
            .annotate(total_sold=Sum("quantity"))
            .order_by("-total_sold")
            .first()
        )

        data = {
            "total_revenue": total_revenue,
            "total_invoices": total_invoices,
            "today_sales": today_sales,
            "today_invoices": today_invoices,
            "low_stock_products": low_stock_products,
            "top_product": top_product
        }

        return Response(data)