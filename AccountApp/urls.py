from django.urls import path

from . import views

urlpatterns = [
    path('bonjour/<str:classe>/', views.bonjour, name='bonjour'),
    path('medecins/', views.ListMedecinView.as_view(), name='liste_medecins'),
    path('medecins/<int:doctor_id>/', views.DetailMedecin, name='detail_medecin'),
    path('patients/', views.ListPatient.as_view(), name='liste_patients'),
    path('patients/<int:patient_id>/rdv/', views.MesRdv, name='mes_rdv'),
    path('patients/<int:patient_id>/rdv/<int:rdv_id>/modifier/', views.UpdateRdv.as_view(), name='update_rdv'),
    path('patients/<int:patient_id>/rdv/<int:rdv_id>/annuler/', views.AnnulerRdv, name='annuler_rdv'),
    path('patients/<int:patient_id>/rdv/<int:rdv_id>/supprimer/', views.DeleteRdv.as_view(), name='delete_rdv'),
]