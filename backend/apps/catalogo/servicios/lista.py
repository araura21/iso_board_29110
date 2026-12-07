"""Lista de verificación de una norma como árbol de apartados (HU-12, RF-06).

La profundidad no es fija: proceso → actividad → tarea, o solo secciones, según
cómo venga la norma. Dos consultas, sin importar el tamaño de la lista. La usan
la página de la lista y, más adelante, el marcado de ítems (HU-13).
"""
from dataclasses import dataclass, field

from ..models import Apartado, Item, Norma


@dataclass
class NodoLista:
    apartado: Apartado
    items: list[Item] = field(default_factory=list)
    hijos: list["NodoLista"] = field(default_factory=list)

    @property
    def total_items(self) -> int:
        return len(self.items) + sum(hijo.total_items for hijo in self.hijos)


def arbol_lista(norma: Norma) -> list[NodoLista]:
    """Devuelve los apartados raíz con sus hijos e ítems activos, en el orden de la norma."""
    nodos = {a.id: NodoLista(a) for a in Apartado.objects.filter(norma=norma)}
    for item in Item.objects.filter(apartado__norma=norma, activo=True):
        nodos[item.apartado_id].items.append(item)
    raices = []
    for nodo in nodos.values():  # ya vienen ordenados por orden y código
        padre = nodos.get(nodo.apartado.padre_id)
        (padre.hijos if padre else raices).append(nodo)
    return raices
