import uuid
from django.contrib import messages
from django.shortcuts import redirect, render
from .models import ConsultationBooking


def consultation_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        city = request.POST.get('city', 'Mumbai').strip()
        topic = request.POST.get('topic', 'portfolio_audit')
        preferred_date = request.POST.get('preferred_date', '')
        preferred_slot = request.POST.get('preferred_slot', '11:00 AM IST')
        surplus = request.POST.get('investable_surplus_band', '₹25L – ₹1Cr')
        notes = request.POST.get('notes', '').strip()
        if full_name and email and phone and preferred_date:
            ref = f"KFA-BK-{uuid.uuid4().hex[:4].upper()}"
            booking = ConsultationBooking.objects.create(
                reference_code=ref,
                full_name=full_name,
                email=email,
                phone=phone,
                city=city,
                topic=topic,
                preferred_date=preferred_date,
                preferred_slot=preferred_slot,
                investable_surplus_band=surplus,
                notes=notes,
            )
            messages.success(request, f'Discovery call scheduled. Reference Code: {booking.reference_code}')
            return render(request, 'consultations/book.html', {'created_booking': booking})
        messages.error(request, 'Please complete all required booking fields.')
    return render(request, 'consultations/book.html')


def track_booking_view(request):
    ref = request.GET.get('ref', '').strip().upper()
    booking = ConsultationBooking.objects.filter(reference_code=ref).first() if ref else None
    return render(request, 'consultations/track.html', {'booking': booking, 'query_ref': ref})
