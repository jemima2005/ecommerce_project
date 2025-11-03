from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from .forms import UserRegisterForm, UserLoginForm


# ==========================================================
# 👤 INSCRIPTION
# ==========================================================
def register_view(request):
    """Inscription d’un nouvel utilisateur + envoi d’un e-mail de bienvenue"""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                login(request, user)

                # ✉️ Envoi d’un e-mail HTML de bienvenue
                if user.email:
                    subject = "🎉 Bienvenue sur MyShop !"
                    from_email = settings.DEFAULT_FROM_EMAIL
                    to = [user.email]

                    # 🧩 Rendu du template HTML d’e-mail
                    html_content = render_to_string('account/email_welcome.html', {
                        'username': user.username,
                        'role': user.role,
                        'site_name': 'MyShop'
                    })

                    # Création du message
                    msg = EmailMultiAlternatives(subject, '', from_email, to)
                    msg.attach_alternative(html_content, "text/html")
                    msg.send()

                # 🔁 Redirection selon le rôle
                if user.role == 'vendeur':
                    return redirect('products:vendeur_dashboard')
                elif user.role == 'client':
                    return redirect('index')
                else:
                    return redirect('/admin/')

            except IntegrityError:
                # Gestion des doublons
                return render(request, 'account/register.html', {
                    'form': form,
                    'error': "❌ Ce nom d'utilisateur existe déjà. Veuillez en choisir un autre."
                })

    else:
        form = UserRegisterForm()

    return render(request, 'account/register.html', {'form': form})


# ==========================================================
# 🔐 CONNEXION
# ==========================================================
def login_view(request):
    """Connexion d’un utilisateur existant"""
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)

                # ✉️ Envoi d’un e-mail de connexion
                if user.email:
                    subject = "👋 Connexion réussie à MyShop"
                    html_content = render_to_string('account/email_login.html', {
                        'username': user.username,
                        'site_name': 'MyShop'
                    })
                    msg = EmailMultiAlternatives(subject, '', settings.DEFAULT_FROM_EMAIL, [user.email])
                    msg.attach_alternative(html_content, "text/html")
                    msg.send()

                # Redirection selon le rôle
                if user.role == 'vendeur':
                    return redirect('products:vendeur_dashboard')
                elif user.role == 'client':
                    return redirect('index')
                else:
                    return redirect('/admin/')
    else:
        form = UserLoginForm()

    return render(request, 'account/login.html', {'form': form})


# ==========================================================
# 🚪 DÉCONNEXION
# ==========================================================
@login_required
def logout_view(request):
    """Déconnexion de l’utilisateur (sans message visuel, mais avec e-mail)"""
    user_email = request.user.email
    username = request.user.username
    logout(request)

    # ✉️ Envoi d’un e-mail de confirmation de déconnexion
    if user_email:
        subject = "🔒 Déconnexion de votre compte MyShop"
        html_content = render_to_string('account/email_logout.html', {
            'username': username,
            'site_name': 'MyShop'
        })
        msg = EmailMultiAlternatives(subject, '', settings.DEFAULT_FROM_EMAIL, [user_email])
        msg.attach_alternative(html_content, "text/html")
        msg.send()

    return redirect('account:login')


# ==========================================================
# 🧾 PROFIL UTILISATEUR
# ==========================================================
@login_required
def profile_view(request):
    """Affiche le profil de l’utilisateur connecté"""
    return render(request, 'account/profile.html', {'user': request.user})
