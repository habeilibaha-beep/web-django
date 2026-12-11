from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView, ListView, UpdateView

from AppointmentApp.models import Appointment
from .models import Doctor, Patient


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


# Partie IV : version fonction
def ListMedecin(request):
    medecins = Doctor.objects.all().order_by('username')
    context = {'medecins': medecins}
    return render(request, 'AccountApp/liste_medecins.html', context)


def DetailMedecin(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    rdvs = doctor.appointments.select_related('patient').all()
    context = {'doctor': doctor, 'rdvs': rdvs}
    return render(request, 'AccountApp/detail_medecin.html', context)


# Partie V : vues génériques
class ListMedecinView(ListView):
    model = Doctor
    template_name = 'AccountApp/liste_medecins.html'
    context_object_name = 'medecins'
    ordering = ['username']


class ListPatient(ListView):
    model = Patient
    template_name = 'AccountApp/liste_patients.html'
    context_object_name = 'patients'
    ordering = ['last_name']


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    rdvs = (
        Appointment.objects.filter(patient=patient)
        .select_related('doctor')
        .order_by('appointment_date')
    )
    context = {'patient': patient, 'rdvs': rdvs}
    return render(request, 'AccountApp/mes_rdv.html', context)


class UpdateRdv(UpdateView):
    model = Appointment
    fields = ['appointment_date', 'reason']      # le statut n'est PAS modifiable
    template_name = 'AccountApp/update_rdv.html'
    pk_url_kwarg = 'rdv_id'

    def get_queryset(self):
        # Seulement les RDV "En attente" de CE patient
        return Appointment.objects.filter(
            status=Appointment.Status.PENDING,
            patient_id=self.kwargs['patient_id'],
        )

    def get_success_url(self):
        return reverse('mes_rdv', args=[self.kwargs['patient_id']])


@require_POST
def AnnulerRdv(request, patient_id, rdv_id):
    rdv = get_object_or_404(Appointment, pk=rdv_id, patient_id=patient_id)
    rdv.status = Appointment.Status.CANCELLED
    rdv.save(update_fields=['status', 'updated_at'])
    return redirect('mes_rdv', patient_id=patient_id)


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = 'AccountApp/delete_rdv.html'
    pk_url_kwarg = 'rdv_id'
    success_url = reverse_lazy('liste_patients')

    def get_queryset(self):
        # Un patient ne peut supprimer que SES rendez-vous
        return Appointment.objects.filter(patient_id=self.kwargs['patient_id'])