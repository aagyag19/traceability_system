from django import forms
from .models import Cooperative, Farmer, Product, Delivery, QualityCheck, Batch, Processing, Packaging, Distribution
from django.db.models import Q

class CooperativeForm(forms.ModelForm):
    class Meta:
        model = Cooperative
        fields = [
            'name',
            'address',
            'contact',
            'email',
            'registration_number',
            'established_date',
            'certifications',
        ]


class FarmerForm(forms.ModelForm):
    class Meta:
        model = Farmer
        fields = [
            'cooperative',
            'name',
            'address',
            'contact',
            'email',
            'date_of_birth',
            'status',
        ]

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'category',
            'description',
            'unit',
            'status',
        ]

class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = [
            'farmer',
            'product',
            'delivery_date',
            'quantity',
            'unit',
            'remarks',
        ]
    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        if quantity <= 0:
            raise forms.ValidationError('Quantity must be more than 0.')
        return quantity
    

class QualityCheckForm(forms.ModelForm):
    class Meta:
        model = QualityCheck
        fields = [
            'delivery',
            'checked_by',
            'check_date',
            'quality_grade',
            'moisture',
            'quantity_accepted',
            'status',
            'remarks',
        ]

    def clean(self):
        data = super().clean()
        delivery = data.get('delivery')
        accepted = data.get('quantity_accepted')
        check_date = data.get('check_date')
        if accepted is not None and accepted < 0:
            self.add_error('quantity_accepted', 'Cannot be negative.')
        elif delivery and accepted is not None and accepted > delivery.quantity:
            self.add_error('quantity_accepted', 'Cannot be more than the delivered quantity.')
        if delivery and check_date and check_date < delivery.delivery_date:
            self.add_error('check_date', 'Cannot be before the delivery date.')
        return data



class BatchForm(forms.ModelForm):
    class Meta:
        model = Batch
        fields = [
            'batch_number',
            'product',
            'deliveries',
            'batch_date',
            'quantity',
            'unit',
            'status',
            'remarks',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        passed = Q(quality_check__status='Passed')
        if self.instance.pk:
            passed |= Q(batches=self.instance)
        other_batches = Batch.objects.exclude(pk=self.instance.pk)
        self.fields['deliveries'].queryset = (
            Delivery.objects.filter(passed)
            .exclude(batches__in=other_batches)
            .distinct()
        )

    def clean(self):
        data = super().clean()
        product = data.get('product')
        deliveries = data.get('deliveries')
        quantity = data.get('quantity')
        unit = data.get('unit')

        if quantity is not None and quantity <= 0:
            self.add_error('quantity', 'Quantity must be more than 0.')

        if not deliveries:
            return data

        if product and deliveries.exclude(product=product).exists():
            self.add_error('deliveries', 'All deliveries must be of the selected product.')

        if unit and deliveries.exclude(unit=unit).exists():
            self.add_error('unit', 'The batch and all its deliveries must use the same unit.')
        elif quantity is not None:
            accepted = sum(
                delivery.quality_check.quantity_accepted
                for delivery in deliveries.select_related('quality_check')
                if hasattr(delivery, 'quality_check')
                and delivery.quality_check.status == 'Passed'
            )
            if quantity > accepted:
                self.add_error(
                    'quantity',
                    f'Quantity cannot be more than the accepted total ({accepted} {unit}).'
                )
        return data
    

class ProcessingForm(forms.ModelForm):
    class Meta:
        model = Processing
        fields = [
            'batch',
            'started_at',
            'completed_at',
            'status',
            'processed_by',
            'process_description',
            'remarks',
        ]

    def clean(self):
        data = super().clean()
        started = data.get('started_at')
        completed = data.get('completed_at')
        if started and completed and completed < started:
            self.add_error('completed_at', 'Cannot be before the start time.')
        return data

class PackagingForm(forms.ModelForm):
    class Meta:
        model = Packaging
        fields = [
            'batch',
            'started_at',
            'completed_at',
            'status',
            'number_of_packages',
            'package_size',
            'package_unit',
            'packaged_by',
            'remarks',
        ]

    def clean(self):
        data = super().clean()
        started = data.get('started_at')
        completed = data.get('completed_at')
        if started and completed and completed < started:
            self.add_error('completed_at', 'Cannot be before the start time.')
        return data

class DistributionForm(forms.ModelForm):
    class Meta:
        model = Distribution
        fields = [
            'batch',
            'recipient_name',
            'destination',
            'dispatch_date',
            'delivery_date',
            'status',
            'remarks',
        ]

    def clean(self):
        data = super().clean()
        dispatched = data.get('dispatch_date')
        delivered = data.get('delivery_date')
        if dispatched and delivered and delivered < dispatched:
            self.add_error('delivery_date', 'Cannot be before the dispatch date.')
        return data