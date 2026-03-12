from rest_framework import serializers
from .models import Customer, Invoice, InvoiceItem


class CustomerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Customer
        fields = '__all__'


class InvoiceItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = InvoiceItem
        fields = ['product', 'quantity', 'price']
        extra_kwargs = {
            'price': {'required': False}
        }


class InvoiceSerializer(serializers.ModelSerializer):

    items = InvoiceItemSerializer(many=True)

    class Meta:
        model = Invoice
        fields = [
            'id',
            'customer',
            'payment_method',
            'status',
            'total',
            'items'
        ]

        read_only_fields = ['total']

    def create(self, validated_data):

        items_data = validated_data.pop('items')

        invoice = Invoice.objects.create(**validated_data)

        total = 0

        for item in items_data:

            product = item['product']
            quantity = item['quantity']
            price = item.get('price', product.price)

            InvoiceItem.objects.create(
                invoice=invoice,
                product=product,
                quantity=quantity,
                price=price
            )

            total += price * quantity

        invoice.total = total
        invoice.save()

        return invoice