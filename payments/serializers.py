from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Payment
        fields = (
            'id',
            'order',
            'amount',
            'gateway',
            'status',
            'authority',
            'transaction_id',
            'created_at',
        )

        read_only_fields = (
            'id',
            'amount',
            'status',
            'authority',
            'transaction_id',
            'created_at',
        )


class PaymentCreateSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)
    gateway = serializers.ChoiceField(
        choices=['zarinpal']
    )