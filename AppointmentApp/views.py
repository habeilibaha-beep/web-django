from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView

from AccountApp.models import Patient
from .forms import AppointmentForm
from .models import Appointment


STATUS_MAP = {
    'en-attente': Appointment.Status.PENDING,
    'confirme': Appointment.Status.CONFIRMED,
    'annule': Appointment.Status.CANCELLED,
}


# Partie IV : vues fonctions
def RdvParStatut(request, status):
    statut = STATUS_MAP[status]
    rdvs = Appointment.objects.filter(status=statut).select_related('doctor', 'patient')
    context = {'rdvs': rdvs, 'libelle': statut.label}
    return render(request, 'AppointmentApp/rdv_par_statut.html', context)


def DetailRdv(request, patient_id, rdv_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    try:
        rdv = Appointment.objects.select_related('doctor').get(pk=rdv_id, patient=patient)
    except Appointment.DoesNotExist:
        raise Http404("Ce rendez-vous n'existe pas ou n'appartient pas à ce patient.")
    context = {'patient': patient, 'rdv': rdv}
    return render(request, 'AppointmentApp/detail_rdv.html', context)


# Partie V : CRUD AppointmentApp
class ListRdv(ListView):
    model = Appointment
    template_name = 'AppointmentApp/liste_rdv.html'
    context_object_name = 'rdvs'

    def get_queryset(self):
        return Appointment.objects.select_related('doctor', 'patient').order_by('appointment_date')


class FicheRdv(DetailView):
    model = Appointment
    template_name = 'AppointmentApp/fiche_rdv.html'
    context_object_name = 'rdv'


class PrendreRdv(CreateView):
    model = Appointment
    form_class = AppointmentForm          # champs : doctor, appointment_date, reason
    template_name = 'AppointmentApp/prendre_rdv.html'

    def dispatch(self, request, *args, **kwargs):
        # Récupère le patient de l'URL (404 s'il n'existe pas)
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_id'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context

    def form_valid(self, form):
        # Le patient n'est pas dans le formulaire : on l'associe ici
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('mes_rdv', args=[self.patient.pk])