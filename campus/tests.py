from django.test import TestCase
from datetime import date
from django.urls import reverse
from .models import ODS, Iniciativa, Organizacion, Comentario

# Create your tests here.


class IniciativaYPortadaTests(TestCase):
    def setUp(self):
        self.ods_clima = ODS.objects.create(
            numero=13, 
            nombre="Acción por el clima", 
            descripcion="Descripción Clima"
        )
        self.org_univ = Organizacion.objects.create(
            nombre="Universidad de Deusto", 
            tipo="UNIVERSIDAD", 
            descripcion="Universidad"
        )

    def test_detalle_inexistente_da_404(self):
        respuesta = self.client.get(reverse("campus:iniciativa_detail", args=[9999]))
        self.assertEqual(respuesta.status_code, 404)

    def test_portada_muestra_la_mas_reciente_de_cada_ods_y_enlace(self):
        antigua = Iniciativa.objects.create(
            titulo="Antigua", 
            descripcion="...", 
            fecha_inicio=date(2024, 3, 1), 
            ods=self.ods_clima
        )
        nueva = Iniciativa.objects.create(
            titulo="Nueva", 
            descripcion="...", 
            fecha_inicio=date(2026, 9, 1), 
            ods=self.ods_clima
        )
        respuesta = self.client.get(reverse("campus:portada"))
        self.assertEqual(respuesta.context["destacadas"], [nueva])
        url_ods = reverse("campus:ods_detail", args=[self.ods_clima.pk])
        self.assertContains(respuesta, f'href="{url_ods}"')

    def test_lista_iniciativas_muestra_iniciativas_y_enlace_ods(self):
        iniciativa = Iniciativa.objects.create(
            titulo="Huertos Urbanos", 
            descripcion="...", 
            fecha_inicio=date(2026, 5, 1), 
            ods=self.ods_clima
        )
        respuesta = self.client.get(reverse("campus:iniciativa_list"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Huertos Urbanos")
        url_ods = reverse("campus:ods_detail", args=[self.ods_clima.pk])
        self.assertContains(respuesta, f'href="{url_ods}"')

    def test_detalle_iniciativa_muestra_ods_y_organizaciones(self):
        iniciativa = Iniciativa.objects.create(
            titulo="Reciclaje Campus", 
            descripcion="...", 
            fecha_inicio=date(2026, 1, 1), 
            ods=self.ods_clima
        )
        iniciativa.organizaciones.add(self.org_univ)
        
        respuesta = self.client.get(reverse("campus:iniciativa_detail", args=[iniciativa.pk]))
        self.assertContains(respuesta, "Acción por el clima")
        self.assertContains(respuesta, "Universidad de Deusto")

class ComentarioTests(TestCase):
    def setUp(self):
        ods = ODS.objects.create(numero=13, nombre="Acción por el clima", descripcion="...")
        self.iniciativa = Iniciativa.objects.create(
            titulo="Huerto", descripcion="...", fecha_inicio=date(2026, 9, 1), ods=ods
        )
        self.url = reverse("campus:iniciativa_detail", args=[self.iniciativa.pk])

    def test_comentario_valido_se_guarda_y_se_muestra(self):
        respuesta = self.client.post(self.url, {"autor": "Ana", "texto": "¡Genial!"})
        self.assertRedirects(respuesta, self.url)
        self.assertEqual(self.iniciativa.comentarios.count(), 1)
        self.assertContains(self.client.get(self.url), "¡Genial!")

    def test_comentario_invalido_no_se_guarda(self):
        respuesta = self.client.post(self.url, {"autor": "", "texto": ""})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Comentario.objects.count(), 0)

    def test_comentario_en_iniciativa_inexistente_da_404(self):
        url = reverse("campus:iniciativa_detail", args=[9999])
        respuesta = self.client.post(url, {"autor": "Ana", "texto": "Hola"})
        self.assertEqual(respuesta.status_code, 404)