from django.shortcuts import render, redirect, get_object_or_404
from config import settings
from urllib.parse import quote
from .models import(
     Cooperative, 
     Farmer, 
     Product, 
     Delivery, 
     QualityCheck, 
     Batch, 
     Processing, 
     Packaging, 
     Distribution
)
from django.contrib.auth.decorators import login_required
from .forms import (
    CooperativeForm,
    FarmerForm,
    ProductForm,
    DeliveryForm,
    QualityCheckForm,
    BatchForm,
    ProcessingForm,
    PackagingForm,
    DistributionForm
)
import qrcode
from io import BytesIO
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import ProtectedError, Count, Sum, Q


def safe_delete(request, obj, label):
    try:
        obj.delete()
        messages.success(request, f'{label} deleted successfully.')
    except ProtectedError:
        messages.error(
            request,
            f'This {label.lower()} cannot be deleted because other records depend on it. '
            'Delete or change those records first.'
        )


def home(request):
    return render(request, 'public/home.html')

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

@login_required
def cooperative_list(request):
    cooperatives = Cooperative.objects.all()
    return render(
        request,
        'cooperatives/cooperative_list.html',
        {'cooperatives': cooperatives}
    )

@login_required
def cooperative_create(request):
    if request.method == 'POST':
        form = CooperativeForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Cooperative added successfully.')
            return redirect('cooperative_list')
    else:
        form = CooperativeForm()

    return render(
        request,
        'cooperatives/cooperative_form.html',
        {'form': form}
    )


@login_required
def cooperative_update(request, pk):
    cooperative = get_object_or_404(Cooperative, pk=pk)

    if request.method == 'POST':
        form = CooperativeForm(request.POST, instance=cooperative)

        if form.is_valid():
            form.save()
            messages.success(request, 'Cooperative updated successfully.')
            return redirect('cooperative_list')
    else:
        form = CooperativeForm(instance=cooperative)

    return render(
        request,
        'cooperatives/cooperative_form.html',
        {
            'form': form,
            'cooperative': cooperative
        }
    )

@login_required
def cooperative_delete(request, pk):
    cooperative = get_object_or_404(Cooperative, pk=pk)

    if request.method == 'POST':
        safe_delete(request, cooperative, 'Cooperative')
        return redirect('cooperative_list')

    return render(
        request,
        'cooperatives/cooperative_confirm_delete.html',
        {'cooperative': cooperative}
    )

@login_required
def farmer_list(request):
    farmers = Farmer.objects.select_related('cooperative').all()

    return render(
        request,
        'farmers/farmer_list.html',
        {'farmers': farmers}
    )

@login_required
def farmer_create(request):
    if request.method == 'POST':
        form = FarmerForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Farmer added successfully.')
            return redirect('farmer_list')
    else:
        form = FarmerForm()

    return render(
        request,
        'farmers/farmer_form.html',
        {'form': form}
    )

@login_required
def farmer_update(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)

    if request.method == 'POST':
        form = FarmerForm(request.POST, instance=farmer)

        if form.is_valid():
            form.save()
            messages.success(request, 'Farmer updated successfully.')
            return redirect('farmer_list')
    else:
        form = FarmerForm(instance=farmer)

    return render(
        request,
        'farmers/farmer_form.html',
        {
            'form': form,
            'farmer': farmer
        }
    )

@login_required
def farmer_delete(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)

    if request.method == 'POST':
        safe_delete(request, farmer, 'Farmer')
        return redirect('farmer_list')

    return render(
        request,
        'farmers/farmer_confirm_delete.html',
        {'farmer': farmer}
    )


@login_required
def product_list(request):
    products = Product.objects.all()

    return render(
        request,
        'products/product_list.html',
        {'products': products}
    )

@login_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully.')
            return redirect('product_list')
    else:
        form = ProductForm()

    return render(
        request,
        'products/product_form.html',
        {'form': form}
    )

@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully.')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        'products/product_form.html',
        {
            'form': form,
            'product': product
        }
    )

@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        safe_delete(request, product, 'Product')
        return redirect('product_list')

    return render(
        request,
        'products/product_confirm_delete.html',
        {'product': product}
    )

@login_required
def delivery_list(request):
    deliveries = Delivery.objects.select_related(
        'farmer',
        'product'
    ).all()

    return render(
        request,
        'deliveries/delivery_list.html',
        {'deliveries': deliveries}
    )


@login_required
def delivery_create(request):
    if request.method == 'POST':
        form = DeliveryForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Delivery added successfully.')
            return redirect('delivery_list')
    else:
        form = DeliveryForm()

    return render(
        request,
        'deliveries/delivery_form.html',
        {'form': form}
    )

@login_required
def delivery_update(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)

    if request.method == 'POST':
        form = DeliveryForm(
            request.POST,
            instance=delivery
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Delivery updated successfully.')
            return redirect('delivery_list')
    else:
        form = DeliveryForm(instance=delivery)

    return render(
        request,
        'deliveries/delivery_form.html',
        {
            'form': form,
            'delivery': delivery
        }
    )

@login_required
def delivery_delete(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)

    if request.method == 'POST':
        if delivery.batches.exists():
            messages.error(request, 'This delivery is used in a batch and cannot be deleted.')
            return redirect('delivery_list')

        safe_delete(request, delivery, 'Delivery')
        return redirect('delivery_list')

    return render(
        request,
        'deliveries/delivery_confirm_delete.html',
        {'delivery': delivery}
    )

@login_required
def quality_check_list(request):
    quality_checks = QualityCheck.objects.select_related(
        'delivery',
        'delivery__farmer',
        'delivery__product'
    ).all()

    return render(
        request,
        'quality_checks/quality_check_list.html',
        {'quality_checks': quality_checks}
    )

@login_required
def quality_check_create(request):
    if request.method == 'POST':
        form = QualityCheckForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Quality check added successfully.')
            return redirect('quality_check_list')
    else:
        form = QualityCheckForm()

    return render(
        request,
        'quality_checks/quality_check_form.html',
        {'form': form}
    )

@login_required
def quality_check_update(request, pk):
    quality_check = get_object_or_404(
        QualityCheck,
        pk=pk
    )

    if request.method == 'POST':
        form = QualityCheckForm(
            request.POST,
            instance=quality_check
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Quality check updated successfully.')
            return redirect('quality_check_list')
    else:
        form = QualityCheckForm(
            instance=quality_check
        )

    return render(
        request,
        'quality_checks/quality_check_form.html',
        {
            'form': form,
            'quality_check': quality_check
        }
    )

@login_required
def quality_check_delete(request, pk):
    quality_check = get_object_or_404(
        QualityCheck,
        pk=pk
    )

    if request.method == 'POST':
        safe_delete(request, quality_check, 'Quality Check')
        return redirect('quality_check_list')

    return render(
        request,
        'quality_checks/quality_check_confirm_delete.html',
        {'quality_check': quality_check}
    )

@login_required
def batch_list(request):
    batches = Batch.objects.select_related(
        'product'
    ).prefetch_related(
        'deliveries'
    ).all()

    return render(
        request,
        'batches/batch_list.html',
        {'batches': batches}
    )

@login_required
def batch_create(request):
    if request.method == 'POST':
        form = BatchForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Batch added successfully.')
            return redirect('batch_list')
    else:
        form = BatchForm()

    return render(
        request,
        'batches/batch_form.html',
        {'form': form}
    )

@login_required
def batch_update(request, pk):
    batch = get_object_or_404(Batch, pk=pk)

    if request.method == 'POST':
        form = BatchForm(
            request.POST,
            instance=batch
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Batch updated successfully.')
            return redirect('batch_list')
    else:
        form = BatchForm(instance=batch)

    return render(
        request,
        'batches/batch_form.html',
        {
            'form': form,
            'batch': batch
        }
    )

@login_required
def batch_delete(request, pk):
    batch = get_object_or_404(Batch, pk=pk)

    if request.method == 'POST':
        safe_delete(request, batch, 'Batch')
        return redirect('batch_list')

    return render(
        request,
        'batches/batch_confirm_delete.html',
        {'batch': batch}
    )

@login_required
def processing_list(request):
    processings = Processing.objects.select_related(
        'batch',
        'batch__product'
    ).all()

    return render(
        request,
        'processing/processing_list.html',
        {'processings': processings}
    )


@login_required
def processing_create(request):
    if request.method == 'POST':
        form = ProcessingForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Processing record added successfully.')
            return redirect('processing_list')
    else:
        form = ProcessingForm()

    return render(
        request,
        'processing/processing_form.html',
        {'form': form}
    )

@login_required
def processing_update(request, pk):
    processing = get_object_or_404(
        Processing,
        pk=pk
    )

    if request.method == 'POST':
        form = ProcessingForm(
            request.POST,
            instance=processing
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Processing record updated successfully.')
            return redirect('processing_list')
    else:
        form = ProcessingForm(
            instance=processing
        )

    return render(
        request,
        'processing/processing_form.html',
        {
            'form': form,
            'processing': processing
        }
    )

@login_required
def processing_delete(request, pk):
    processing = get_object_or_404(
        Processing,
        pk=pk
    )

    if request.method == 'POST':
        safe_delete(request, processing, 'Processing Record')
        return redirect('processing_list')

    return render(
        request,
        'processing/processing_confirm_delete.html',
        {'processing': processing}
    )

@login_required
def packaging_list(request):
    packagings = Packaging.objects.select_related(
        'batch',
        'batch__product'
    ).all()

    return render(
        request,
        'packaging/packaging_list.html',
        {'packagings': packagings}
    )

@login_required
def packaging_create(request):
    if request.method == 'POST':
        form = PackagingForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Packaging record added successfully.')
            return redirect('packaging_list')
    else:
        form = PackagingForm()

    return render(
        request,
        'packaging/packaging_form.html',
        {'form': form}
    )

@login_required
def packaging_update(request, pk):
    packaging = get_object_or_404(
        Packaging,
        pk=pk
    )

    if request.method == 'POST':
        form = PackagingForm(
            request.POST,
            instance=packaging
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Packaging record updated successfully.')
            return redirect('packaging_list')
    else:
        form = PackagingForm(
            instance=packaging
        )

    return render(
        request,
        'packaging/packaging_form.html',
        {
            'form': form,
            'packaging': packaging
        }
    )

@login_required
def packaging_delete(request, pk):
    packaging = get_object_or_404(
        Packaging,
        pk=pk
    )

    if request.method == 'POST':
        safe_delete(request, packaging, 'Packaging')
        return redirect('packaging_list')

    return render(
        request,
        'packaging/packaging_confirm_delete.html',
        {'packaging': packaging}
    )

@login_required
def distribution_list(request):
    distributions = Distribution.objects.select_related(
        'batch',
        'batch__product'
    ).all()

    return render(
        request,
        'distribution/distribution_list.html',
        {'distributions': distributions}
    )

@login_required
def distribution_create(request):
    if request.method == 'POST':
        form = DistributionForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Distribution record added successfully.')
            return redirect('distribution_list')
    else:
        form = DistributionForm()

    return render(
        request,
        'distribution/distribution_form.html',
        {'form': form}
    )

@login_required
def distribution_update(request, pk):
    distribution = get_object_or_404(
        Distribution,
        pk=pk
    )

    if request.method == 'POST':
        form = DistributionForm(
            request.POST,
            instance=distribution
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Distribution record updated successfully.')
            return redirect('distribution_list')
    else:
        form = DistributionForm(
            instance=distribution
        )

    return render(
        request,
        'distribution/distribution_form.html',
        {
            'form': form,
            'distribution': distribution
        }
    )

@login_required
def distribution_delete(request, pk):
    distribution = get_object_or_404(
        Distribution,
        pk=pk
    )

    if request.method == 'POST':
        safe_delete(request, distribution, 'Distribution')
        return redirect('distribution_list')

    return render(
        request,
        'distribution/distribution_confirm_delete.html',
        {'distribution': distribution}
    )


def verify_batch(request):
    batch = None
    batch_number = request.GET.get('batch_number')

    if batch_number:
        try:
            batch = Batch.objects.select_related(
                'product'
            ).prefetch_related(
                'deliveries__farmer__cooperative'
            ).get(
                batch_number=batch_number
            )
        except Batch.DoesNotExist:
            batch = None

    quality_checks = []
    processing = None
    packaging = None
    distributions = []

    if batch:
        # Get quality check from the deliveries used in this batch
        quality_checks = QualityCheck.objects.filter(
            delivery__in=batch.deliveries.all()
        )

        # Get processing record
        try:
            processing = batch.processing
        except Processing.DoesNotExist:
            processing = None

        # Get packaging record
        try:
            packaging = batch.packaging
        except Packaging.DoesNotExist:
            packaging = None

        # Get distribution records
        distributions = batch.distributions.all()

    return render(
        request,
        'public/verify_batch.html',
        {
            'batch': batch,
            'batch_number': batch_number,
            'quality_checks': quality_checks,
            'processing': processing,
            'packaging': packaging,
            'distributions': distributions,
        }
    )

@login_required
def batch_qr(request, pk):
    batch = get_object_or_404(Batch, pk=pk)

    path = f'/verify/?batch_number={quote(batch.batch_number)}'
    if settings.SITE_BASE_URL:
        verification_url = settings.SITE_BASE_URL + path
    else:
        verification_url = request.build_absolute_uri(path)

    qr = qrcode.make(verification_url)

    buffer = BytesIO()
    qr.save(buffer, format='PNG')

    return HttpResponse(
        buffer.getvalue(),
        content_type='image/png'
    )





@login_required
def reports(request):
    farmer_report = (
        Delivery.objects
        .values('farmer_id', 'farmer__name', 'unit')
        .annotate(
            deliveries=Count('id'),
            delivered=Sum('quantity'),
            accepted=Sum(
                'quality_check__quantity_accepted',
                filter=Q(quality_check__status='Passed')
            ),
        )
        .order_by('farmer__name', 'farmer_id', 'unit')
    )

    batch_report = (
        Batch.objects
        .values('status')
        .annotate(total=Count('id'))
        .order_by('status')
    )

    production_report = (
        Batch.objects
        .values('product_id', 'product__name', 'unit')
        .annotate(
            batches=Count('id'),
            quantity=Sum('quantity'),
            processed=Count('processing', filter=Q(processing__status='Completed')),
            packages=Sum('packaging__number_of_packages', filter=Q(packaging__status='Completed')),
        )
        .order_by('product__name', 'product_id', 'unit')
    )

    return render(
        request,
        'reports/reports.html',
        {
            'farmer_report': farmer_report,
            'batch_report': batch_report,
            'production_report': production_report,
        }
    )