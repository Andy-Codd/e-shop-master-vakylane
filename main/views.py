
from django.shortcuts import render

def home(request):
    return render(request, 'index.html')

def login(request):
    return render(request, 'login.html')

def inscription(request):
    return render(request, "s'incrire.html")

def acceuil2(request):
    return render(request, "acceuil2.html")

def catalogue1(request):
    return render(request, "catalogue1.html")

def historique(request):
    return render(request, "historique.html")

def payement(request):
    return render(request, "payement.html")

def daschboard(request):
    return render(request, "daschboard.html")

def addarticle(request):
    return render(request, "addarticle.html")

def promotions(request):
    return render(request, "promotions.html")

def panierad(request):
    return render(request, "panierad.html")

def listuser(request):
    return render(request, "listuser.html")

def formmotif(request):
    return render(request, "formmotif.html")

def ia(request):
    return render(request, "ia.html")

def recommander(request):
    return render(request, "p.recommander.html")

def about(request):
    return render(request, "about.html")