from django.contrib import admin

from .models import Apartado, Familia, Item, Norma, Perfil, TipoDocumento

admin.site.register([Familia, TipoDocumento, Perfil, Norma, Apartado, Item])
