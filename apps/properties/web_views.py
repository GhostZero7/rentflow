from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Property, Unit
from .services import PropertyService


@login_required
def properties_list(request):
    """List all properties"""
    landlord = request.user.landlord_profile
    properties = Property.objects.filter(landlord=landlord).prefetch_related('units')
    
    # Calculate stats for each property
    for prop in properties:
        prop.occupancy_rate = prop.get_occupancy_rate()
        prop.total_units = prop.units.count()
        prop.vacant_count = prop.get_vacant_units().count()
    
    context = {
        'properties': properties,
    }
    return render(request, 'properties/list.html', context)


@login_required
def property_detail(request, property_id):
    """Property detail with units"""
    landlord = request.user.landlord_profile
    property_obj = get_object_or_404(Property, id=property_id, landlord=landlord)
    units = property_obj.units.all()
    
    context = {
        'property': property_obj,
        'units': units,
        'occupancy_rate': property_obj.get_occupancy_rate(),
    }
    return render(request, 'properties/detail.html', context)


@login_required
def property_create(request):
    """Create new property"""
    if request.method == 'POST':
        landlord = request.user.landlord_profile
        data = {
            'name': request.POST.get('name'),
            'address': request.POST.get('address'),
            'city': request.POST.get('city'),
            'country': request.POST.get('country', 'Zambia'),
        }
        
        try:
            property_obj = PropertyService.create_property(landlord, data)
            messages.success(request, f'Property "{property_obj.name}" created successfully!')
            return redirect('property_detail', property_id=property_obj.id)
        except Exception as e:
            messages.error(request, f'Error creating property: {str(e)}')
    
    return render(request, 'properties/create.html')


@login_required
def unit_create(request, property_id):
    """Add unit to property"""
    landlord = request.user.landlord_profile
    property_obj = get_object_or_404(Property, id=property_id, landlord=landlord)
    
    if request.method == 'POST':
        data = {
            'unit_number': request.POST.get('unit_number'),
            'unit_type': request.POST.get('unit_type'),
            'base_rent_amount': request.POST.get('base_rent_amount'),
        }
        
        try:
            unit = PropertyService.create_unit(landlord, str(property_id), data)
            messages.success(request, f'Unit {unit.unit_number} added successfully!')
            return redirect('property_detail', property_id=property_id)
        except Exception as e:
            messages.error(request, f'Error adding unit: {str(e)}')
    
    context = {
        'property': property_obj,
    }
    return render(request, 'properties/unit_create.html', context)
