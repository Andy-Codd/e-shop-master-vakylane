
from django.urls import path
from main.views import *

urlpatterns = [
     path('', home, name='home'),
     path('login', login, name='login'),
     path('inscription', inscription, name='inscription'),
     path('accueil2', acceuil2, name='acceuil2'),
     path('catalogue1', catalogue1, name='catalogue1'),
     path('historique', historique, name='historique'),
     path('payement', payement, name='payement'),
     path('daschboard', daschboard, name='daschboard'),
     path('addarticle', addarticle, name='addarticle'),
     path('promotions', promotions, name='promotions'),
     path('panierad', panierad, name='panierad'),
     path('listuser', listuser, name='listuser'),
     path('formmotif', formmotif, name='formmotif'),
     path('ia', ia, name='ia'),
     path('p.recommander', recommander, name='p.recommander'),
     path('about', about, name='about'),
]
