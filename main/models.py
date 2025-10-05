from django.db import models
from django.contrib.auth.models import AbstractUser

class Utilisateur(AbstractUser):
    # The AbstractUser model already contains username, password, etc.
    # Add any additional fields if necessary
    pass

class Client(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, primary_key=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.utilisateur.email

class Categorie(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom

class Produit(models.Model):
    nom = models.CharField(max_length=200)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    image = models.ImageField(upload_to='produits/', blank=True, null=True)

    def est_disponible(self):
        return self.stock > 0

    def __str__(self):
        return self.nom

class Promotion(models.Model):
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='promotions')
    taux_reduction = models.DecimalField(max_digits=5, decimal_places=2)  # e.g., 0.10 for 10%
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()

    def est_active(self):
        from django.utils import timezone
        now = timezone.now()
        return self.date_debut <= now <= self.date_fin

    def __str__(self):
        return f"Promotion for {self.produit.nom}"

class Panier(models.Model):
    client = models.OneToOneField(Client, on_delete=models.CASCADE)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Panier of {self.client.utilisateur.username}"

class LignePanier(models.Model):
    panier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.IntegerField(default=1)

    def sous_total(self):
        return self.produit.prix * self.quantite

class Commande(models.Model):
    STATUT_CHOICES = (
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('annulee', 'Annulée'),
    )
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Commande {self.id} by {self.client.utilisateur.username}"

class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.IntegerField()
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)

class Paiement(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)
    methode = models.CharField(max_length=50)
    statut = models.CharField(max_length=20)

class Recommandation(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    produit_propose = models.ForeignKey(Produit, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)

# from django.db import models
# from django.contrib.auth.models import AbstractUser

# # We'll extend Django's default User model for the Utilisateur class.
# class Utilisateur(AbstractUser):
#     # No extra fields are needed based on your diagram, but you can add them here.
#     # For example: telephone_number = models.CharField(max_length=20, blank=True)
#     pass

# class Client(models.Model):
#     id = models.AutoField(primary_key=True)
#     utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE)

#     def __str__(self):
#         return self.utilisateur.username

# class Admin(models.Model):
#     id = models.AutoField(primary_key=True)
#     utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE)

#     def __str__(self):
#         return self.utilisateur.username

# class Produit(models.Model):
#     id = models.AutoField(primary_key=True)
#     nom = models.CharField(max_length=255)
#     description = models.TextField()
#     prix = models.DecimalField(max_digits=10, decimal_places=2)
#     stock = models.IntegerField()
#     categorie = models.CharField(max_length=100)
#     est_disponible = models.BooleanField(default=True)

#     def __str__(self):
#         return self.nom

# class Panier(models.Model):
#     id = models.AutoField(primary_key=True)
#     date_creation = models.DateTimeField(auto_now_add=True)
#     client = models.OneToOneField(Client, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"Panier de {self.client.utilisateur.username}"

# class LignePanier(models.Model):
#     id = models.AutoField(primary_key=True)
#     quantite = models.IntegerField()
#     sous_total = models.DecimalField(max_digits=10, decimal_places=2)
#     panier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='lignes_panier')
#     produit = models.ForeignKey(Produit, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"{self.quantite} x {self.produit.nom}"

# class Commande(models.Model):
#     id = models.AutoField(primary_key=True)
#     date = models.DateField(auto_now_add=True)
#     statut = models.CharField(max_length=50)
#     total = models.DecimalField(max_digits=10, decimal_places=2)
#     client = models.ForeignKey(Client, on_delete=models.CASCADE)
#     panier = models.OneToOneField(Panier, on_delete=models.SET_NULL, null=True, blank=True)

#     def __str__(self):
#         return f"Commande #{self.id} par {self.client.utilisateur.username}"

# class LigneCmde(models.Model):
#     id = models.AutoField(primary_key=True)
#     quantite = models.IntegerField()
#     prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
#     commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes_commande')
#     produit = models.ForeignKey(Produit, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"{self.quantite} x {self.produit.nom}"

# class HistoriqueCmnde(models.Model):
#     id = models.AutoField(primary_key=True)
#     produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
#     date = models.DateField(auto_now_add=True)
#     client = models.ForeignKey(Client, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"Historique de {self.client.utilisateur.username} pour {self.produit.nom}"

# class Promotion(models.Model):
#     id = models.AutoField(primary_key=True)
#     nom = models.CharField(max_length=255)
#     taux_reduction = models.FloatField()
#     date_deb = models.DateField()
#     date_fin = models.DateField()
#     est_active = models.BooleanField(default=True)
#     produits = models.ManyToManyField(Produit, related_name='promotions')

#     def __str__(self):
#         return self.nom

# class Paiement(models.Model):
#     id = models.AutoField(primary_key=True)
#     montant = models.DecimalField(max_digits=10, decimal_places=2)
#     date = models.DateField(auto_now_add=True)
#     methode = models.CharField(max_length=100)
#     statut = models.CharField(max_length=50)
#     commande = models.OneToOneField(Commande, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"Paiement pour Commande #{self.commande.id}"

# class Recommandation(models.Model):
#     id = models.AutoField(primary_key=True)
#     produit_proposer = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='recommandations_produit')
#     date = models.DateField(auto_now_add=True)
#     produit_concerne = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='recommandations_concerne')
#     client = models.ForeignKey(Client, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"Recommandation pour {self.client.utilisateur.username}"