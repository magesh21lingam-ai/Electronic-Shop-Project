from django.db import models
from decimal import Decimal

from apps.products.models import Product
from apps.products.utils import send_low_stock_alert


class Customer(models.Model):

    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    address = models.TextField(default="N/A")
    location = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.name} - {self.phone}"


class Invoice(models.Model):

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="invoices"
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    payment_method = models.CharField(max_length=50)
    status = models.CharField(max_length=50)

    created_at = models.DateTimeField(auto_now_add=True)

    def calculate_total(self):

        total = sum(
            (item.price or Decimal("0.00")) * item.quantity
            for item in self.items.all()
        )

        self.total = total
        self.save(update_fields=["total"])

    def __str__(self):
        return f"Invoice {self.id} - {self.customer.name}"


class InvoiceItem(models.Model):

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.IntegerField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    # Item total for invoice template
    @property
    def item_total(self):

        if self.price:
            return self.price * self.quantity
        return Decimal("0.00")

    def save(self, *args, **kwargs):

        # If new item
        if not self.pk:

            if not self.price:
                self.price = self.product.price

            if self.product.stock < self.quantity:
                raise ValueError("Not enough stock")

            # Reduce stock
            self.product.stock -= self.quantity
            self.product.save()

        super().save(*args, **kwargs)

        # Check low stock
        if self.product.stock <= self.product.min_stock:
            send_low_stock_alert(self.product)

        # Update invoice total
        self.invoice.calculate_total()

    def delete(self, *args, **kwargs):

        # Restore stock
        self.product.stock += self.quantity
        self.product.save()

        invoice = self.invoice

        super().delete(*args, **kwargs)

        # Recalculate invoice total
        invoice.calculate_total()

    def __str__(self):
        return f"{self.product.name} ({self.quantity})"