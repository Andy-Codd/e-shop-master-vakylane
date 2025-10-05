
from django.contrib.auth import authenticate, login as auth_login
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.http import JsonResponse
from decimal import Decimal
from .models import (
    Utilisateur, Client, Produit, Categorie, Promotion,
    Panier, LignePanier, Commande, LigneCommande,
    Paiement, Recommandation
)

def home(request):
    return render(request, 'index.html')

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        if email == "admin" or email == 'admin@gmail.com':
            email = "admin"
        else: 
            email = "Client-"+email
        user = authenticate(request, username=email, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('acceuil2')
        else:
            return render(request, 'login.html', {'error': "Email ou mot de passe incorrect."})
    return render(request, 'login.html')

def inscription(request):
    if request.method == 'POST':
        first_name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        Client.objects.create(
            utilisateur=Utilisateur.objects.create_user(
                username="Client-" + str(email),
                first_name=first_name,
                email=email,
                password=password
            ),
            phone=phone,
            address=address
        )
        return render(request, 'login.html', {'message': 'Inscription réussie. Veuillez vous connecter.'})
    else:
        return render(request, 's\'incrire.html')


# =============== VUES CLIENT ===============

@login_required
def acceuil2(request):
    """Page d'accueil avec produits en vedette et promotions actives"""
    try:
        client = Client.objects.get(utilisateur=request.user)
    except Client.DoesNotExist:
        client = None
    
    # Toutes les catégories
    categories = Categorie.objects.all()
    
    # Produits avec promotions actives
    produits_promo = Produit.objects.filter(
        promotions__date_debut__lte=timezone.now(),
        promotions__date_fin__gte=timezone.now(),
        stock__gt=0
    ).prefetch_related('promotions', 'categorie').distinct()[:6]
    
    # Produits populaires (les plus commandés)
    produits_populaires = Produit.objects.filter(
        stock__gt=0
    ).annotate(
        nb_commandes=Count('lignecommande')
    ).order_by('-nb_commandes')[:6]
    
    # Recommandations personnalisées si client connecté
    recommandations = []
    if client:
        recommandations = Recommandation.objects.filter(
            client=client
        ).select_related('produit_propose__categorie').order_by('-date')[:4]
    
    context = {
        'produits_promo': produits_promo,
        'produits_populaires': produits_populaires,
        'recommandations': recommandations,
        'categories': categories,
        'client': client,
    }
    return render(request, "acceuil2.html", context)


def catalogue1(request):
    """Catalogue de produits avec filtres et recherche"""
    produits = Produit.objects.filter(stock__gt=0)
    categories = Categorie.objects.all()
    
    # Recherche
    query = request.GET.get('q', '')
    if query:
        produits = produits.filter(
            Q(nom__icontains=query) | 
            Q(description__icontains=query)
        )
    
    # Filtre par catégorie
    categorie_id = request.GET.get('categorie', '')
    if categorie_id:
        produits = produits.filter(categorie_id=categorie_id)
    
    # Filtre par prix
    prix_min = request.GET.get('prix_min', '')
    prix_max = request.GET.get('prix_max', '')
    if prix_min:
        produits = produits.filter(prix__gte=prix_min)
    if prix_max:
        produits = produits.filter(prix__lte=prix_max)
    
    # Tri
    tri = request.GET.get('tri', '')
    if tri == 'prix_asc':
        produits = produits.order_by('prix')
    elif tri == 'prix_desc':
        produits = produits.order_by('-prix')
    elif tri == 'nom':
        produits = produits.order_by('nom')
    
    context = {
        'produits': produits,
        'categories': categories,
        'query': query,
        'categorie_id': categorie_id,
    }
    return render(request, "catalogue1.html", context)


@login_required
def panier_view(request):
    """Affichage et gestion du panier"""
    client = get_object_or_404(Client, utilisateur=request.user)
    panier, created = Panier.objects.get_or_create(client=client)
    
    lignes = panier.lignes.all()
    total = sum(ligne.sous_total() for ligne in lignes)
    
    context = {
        'panier': panier,
        'lignes': lignes,
        'total': total,
    }
    return render(request, "panier.html", context)


@login_required
def ajouter_au_panier(request, produit_id):
    """Ajouter un produit au panier"""
    client = get_object_or_404(Client, utilisateur=request.user)
    produit = get_object_or_404(Produit, id=produit_id)
    panier, created = Panier.objects.get_or_create(client=client)
    
    quantite = int(request.POST.get('quantite', 1))
    
    if quantite > produit.stock:
        messages.error(request, f"Stock insuffisant. Disponible: {produit.stock}")
        return redirect('catalogue1')
    
    ligne, created = LignePanier.objects.get_or_create(
        panier=panier,
        produit=produit,
        defaults={'quantite': quantite}
    )
    
    if not created:
        ligne.quantite += quantite
        if ligne.quantite > produit.stock:
            messages.error(request, f"Stock insuffisant. Disponible: {produit.stock}")
            ligne.quantite = produit.stock
        ligne.save()
    
    messages.success(request, f"{produit.nom} ajouté au panier")
    return redirect('panier')


@login_required
def modifier_ligne_panier(request, ligne_id):
    """Modifier la quantité d'une ligne du panier"""
    ligne = get_object_or_404(LignePanier, id=ligne_id)
    
    if ligne.panier.client.utilisateur != request.user:
        messages.error(request, "Action non autorisée")
        return redirect('panier')
    
    action = request.POST.get('action')
    
    if action == 'augmenter':
        if ligne.quantite < ligne.produit.stock:
            ligne.quantite += 1
            ligne.save()
        else:
            messages.warning(request, "Stock maximum atteint")
    elif action == 'diminuer':
        if ligne.quantite > 1:
            ligne.quantite -= 1
            ligne.save()
        else:
            ligne.delete()
            messages.info(request, "Produit retiré du panier")
    elif action == 'supprimer':
        ligne.delete()
        messages.info(request, "Produit retiré du panier")
    
    return redirect('panier')


@login_required
def passer_commande(request):
    """Créer une commande à partir du panier"""
    client = get_object_or_404(Client, utilisateur=request.user)
    panier = get_object_or_404(Panier, client=client)
    
    lignes = panier.lignes.all()
    
    if not lignes:
        messages.error(request, "Votre panier est vide")
        return redirect('panier')
    
    # Calculer le total avec promotions
    total = Decimal('0.00')
    lignes_commande_data = []
    
    for ligne in lignes:
        produit = ligne.produit
        prix_unitaire = produit.prix
        
        # Vérifier s'il y a une promotion active
        promotion = produit.promotions.filter(
            date_debut__lte=timezone.now(),
            date_fin__gte=timezone.now()
        ).first()
        
        if promotion:
            prix_unitaire = prix_unitaire * (1 - promotion.taux_reduction)
        
        # Vérifier le stock
        if ligne.quantite > produit.stock:
            messages.error(request, f"Stock insuffisant pour {produit.nom}")
            return redirect('panier')
        
        lignes_commande_data.append({
            'produit': produit,
            'quantite': ligne.quantite,
            'prix_unitaire': prix_unitaire
        })
        total += prix_unitaire * ligne.quantite
    
    # Créer la commande
    commande = Commande.objects.create(
        client=client,
        total=total,
        statut='en_attente'
    )
    
    # Créer les lignes de commande et déduire du stock
    for data in lignes_commande_data:
        LigneCommande.objects.create(
            commande=commande,
            produit=data['produit'],
            quantite=data['quantite'],
            prix_unitaire=data['prix_unitaire']
        )
        data['produit'].stock -= data['quantite']
        data['produit'].save()
    
    # Vider le panier
    lignes.delete()
    
    messages.success(request, f"Commande #{commande.id} créée avec succès")
    return redirect('payement', commande_id=commande.id)


@login_required
def payement(request, commande_id=None):
    """Page de paiement"""
    client = get_object_or_404(Client, utilisateur=request.user)
    commande = None
    
    if commande_id:
        commande = get_object_or_404(Commande, id=commande_id, client=client)
    
    if request.method == 'POST' and commande:
        methode = request.POST.get('methode')
        
        # Créer le paiement
        paiement = Paiement.objects.create(
            commande=commande,
            montant=commande.total,
            methode=methode,
            statut='confirmé'
        )
        
        # Mettre à jour le statut de la commande
        commande.statut = 'confirmee'
        commande.save()
        
        messages.success(request, "Paiement effectué avec succès")
        return redirect('historique')
    
    context = {
        'commande': commande,
    }
    return render(request, "payement.html", context)


@login_required
def historique(request):
    """Historique des commandes du client"""
    client = get_object_or_404(Client, utilisateur=request.user)
    commandes = Commande.objects.filter(client=client).order_by('-date')
    
    context = {
        'commandes': commandes,
    }
    return render(request, "historique.html", context)


@login_required
def annuler_commande(request, commande_id):
    """Annuler une commande"""
    client = get_object_or_404(Client, utilisateur=request.user)
    commande = get_object_or_404(Commande, id=commande_id, client=client)
    
    if commande.statut == 'en_attente':
        # Remettre les produits en stock
        for ligne in commande.lignes.all():
            ligne.produit.stock += ligne.quantite
            ligne.produit.save()
        
        commande.statut = 'annulee'
        commande.save()
        messages.success(request, "Commande annulée")
    else:
        messages.error(request, "Impossible d'annuler cette commande")
    
    return redirect('historique')


# =============== VUES ADMIN ===============

@login_required
def daschboard(request):
    """Tableau de bord administrateur"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    # Statistiques
    nb_produits = Produit.objects.count()
    nb_clients = Client.objects.count()
    nb_commandes = Commande.objects.count()
    
    commandes_attente = Commande.objects.filter(statut='en_attente').count()
    
    # Revenus
    revenus_total = Commande.objects.filter(
        statut='confirmee'
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Produits faible stock
    produits_faible_stock = Produit.objects.filter(stock__lt=10).order_by('stock')
    
    # Dernières commandes
    dernieres_commandes = Commande.objects.order_by('-date')[:10]
    
    context = {
        'nb_produits': nb_produits,
        'nb_clients': nb_clients,
        'nb_commandes': nb_commandes,
        'commandes_attente': commandes_attente,
        'revenus_total': revenus_total,
        'produits_faible_stock': produits_faible_stock,
        'dernieres_commandes': dernieres_commandes,
    }
    return render(request, "daschboard.html", context)


@login_required
def addarticle(request):
    """Ajouter/Modifier un produit"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    categories = Categorie.objects.all()
    produits = Produit.objects.all().order_by('-id')
    
    if request.method == 'POST':
        produit_id = request.POST.get('produit_id')
        
        if produit_id:  # Modification
            produit = get_object_or_404(Produit, id=produit_id)
        else:  # Création
            produit = Produit()
        
        produit.nom = request.POST.get('nom')
        produit.description = request.POST.get('description')
        produit.prix = request.POST.get('prix')
        produit.stock = request.POST.get('stock')
        
        categorie_id = request.POST.get('categorie')
        if categorie_id:
            produit.categorie_id = categorie_id
        
        produit.save()
        
        action = "modifié" if produit_id else "ajouté"
        messages.success(request, f"Produit {action} avec succès")
        return redirect('addarticle')
    
    context = {
        'categories': categories,
        'produits': produits,
    }
    return render(request, "addarticle.html", context)


@login_required
def supprimer_produit(request, produit_id):
    """Supprimer un produit"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    produit = get_object_or_404(Produit, id=produit_id)
    produit.delete()
    messages.success(request, "Produit supprimé")
    return redirect('addarticle')


@login_required
def promotions(request):
    """Gérer les promotions"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    promotions_list = Promotion.objects.all().order_by('-date_debut')
    produits = Produit.objects.all()
    
    if request.method == 'POST':
        produit_id = request.POST.get('produit')
        taux_reduction = request.POST.get('taux_reduction')
        date_debut = request.POST.get('date_debut')
        date_fin = request.POST.get('date_fin')
        
        Promotion.objects.create(
            produit_id=produit_id,
            taux_reduction=Decimal(taux_reduction) / 100,
            date_debut=date_debut,
            date_fin=date_fin
        )
        
        messages.success(request, "Promotion créée avec succès")
        return redirect('promotions')
    
    context = {
        'promotions': promotions_list,
        'produits': produits,
    }
    return render(request, "promotions.html", context)


@login_required
def supprimer_promotion(request, promo_id):
    """Supprimer une promotion"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    promotion = get_object_or_404(Promotion, id=promo_id)
    promotion.delete()
    messages.success(request, "Promotion supprimée")
    return redirect('promotions')


@login_required
def panierad(request):
    """Vue admin des paniers actifs"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    paniers = Panier.objects.all().prefetch_related('lignes__produit')
    
    context = {
        'paniers': paniers,
    }
    return render(request, "panierad.html", context)


@login_required
def listuser(request):
    """Liste des utilisateurs/clients"""
    if not request.user.is_staff:
        messages.error(request, "Accès non autorisé")
        return redirect('acceuil2')
    
    clients = Client.objects.all().select_related('utilisateur')
    
    context = {
        'clients': clients,
    }
    return render(request, "listuser.html", context)


@login_required
def formmotif(request):
    """Formulaire de contact/motif"""
    if request.method == 'POST':
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        sujet = request.POST.get('sujet')
        message = request.POST.get('message')
        
        # Ici vous pouvez enregistrer le message dans la BDD ou envoyer un email
        # Pour l'instant, on affiche juste un message de succès
        
        messages.success(request, f"Merci {nom} ! Votre message a été envoyé. Nous vous répondrons dans les plus brefs délais.")
        return redirect('acceuil2')
    
    return render(request, "formmotif.html")


# =============== VUES IA / RECOMMANDATIONS ===============

@login_required
def ia(request):
    """Page IA Chat et Promotions pour les clients"""
    # Statistiques sur les recommandations
    nb_recommandations = Recommandation.objects.count()
    
    # Promotions actives
    promotions_actives = Promotion.objects.filter(
        date_debut__lte=timezone.now(),
        date_fin__gte=timezone.now()
    ).select_related('produit__categorie').order_by('-date_debut')[:10]
    
    context = {
        'nb_recommandations': nb_recommandations,
        'promotions_actives': promotions_actives,
    }
    return render(request, "ia.html", context)


@login_required
def recommander(request):
    """Générer des recommandations personnalisées"""
    try:
        client = Client.objects.get(utilisateur=request.user)
    except Client.DoesNotExist:
        messages.error(request, "Profil client non trouvé")
        return redirect('acceuil2')
    
    # Algorithme de recommandation basique
    # 1. Produits de catégories déjà achetées
    categories_achetees = Categorie.objects.filter(
        produit__lignecommande__commande__client=client
    ).distinct()
    
    # 2. Produits similaires aux produits achetés
    produits_achetes = Produit.objects.filter(
        lignecommande__commande__client=client
    ).distinct()
    
    # 3. Produits populaires non encore achetés dans les catégories préférées
    recommandations_produits = Produit.objects.filter(
        categorie__in=categories_achetees,
        stock__gt=0
    ).exclude(
        id__in=produits_achetes
    ).annotate(
        popularite=Count('lignecommande')
    ).order_by('-popularite')[:10]
    
    # Si pas assez de recommandations, ajouter des produits populaires généraux
    if recommandations_produits.count() < 6:
        produits_supplementaires = Produit.objects.filter(
            stock__gt=0
        ).exclude(
            id__in=produits_achetes
        ).exclude(
            id__in=recommandations_produits
        ).annotate(
            popularite=Count('lignecommande')
        ).order_by('-popularite')[:6]
        
        recommandations_produits = list(recommandations_produits) + list(produits_supplementaires)
    
    # Enregistrer les recommandations
    for produit in recommandations_produits[:10]:
        Recommandation.objects.get_or_create(
            client=client,
            produit_propose=produit,
            defaults={'date': timezone.now()}
        )
    
    context = {
        'recommandations': recommandations_produits,
    }
    return render(request, "p.recommander.html", context)


def about(request):
    """Page à propos"""
    return render(request, "about.html")