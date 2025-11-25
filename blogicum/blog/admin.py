from django.contrib import admin

from .models import Category, Location, Post, Comment


sites_for_reg = (Category, Location, Post, Comment)
admin.site.register(sites_for_reg)
