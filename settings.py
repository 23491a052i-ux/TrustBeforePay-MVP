import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent
SECRET_KEY=os.environ.get('SECRET_KEY','local-demo-only-change-before-deployment')
DEBUG=os.environ.get('DEBUG','1')=='1'
ALLOWED_HOSTS=os.environ.get('ALLOWED_HOSTS','localhost,127.0.0.1').split(',')
ROOT_URLCONF='urls'
INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.sessions']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.csrf.CsrfViewMiddleware']
SESSION_ENGINE='django.contrib.sessions.backends.signed_cookies'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True}]
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
