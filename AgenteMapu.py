from AgenteIA.AgenteBuscador import AgenteBuscador
from copy import deepcopy


class AgenteMapu(AgenteBuscador):

    def __init__(self):
        AgenteBuscador.__init__(self)
        self.set_estado_inicial([3, 3, 1])
        self.set_estado_meta([0, 0, 0])
        self.tecnica = "amplitud"
        self.set_tecnica("amplitud")
        self.acciones = []

    def es_valido(self, estado):
        """
        Verifica que el estado cumpla las restricciones del problema:
        - pacificos y verdugos entre 0 y 3
        - En ninguna orilla los verdugos superan a los pacificos, a menos que pacificos == 0
        """
        p, v, b = estado
        if not (0 <= p <= 3 and 0 <= v <= 3 and b in (0, 1)):
            return False

        p_der = 3 - p
        v_der = 3 - v

        # Restriccion orilla izquierda
        if p > 0 and p < v:
            return False

        # Restriccion orilla derecha
        if p_der > 0 and p_der < v_der:
            return False

        return True

    def get_hijos(self, estado):
        """
        Genera todos los estados validos alcanzables desde el estado actual en 1 movimiento.
        """
        p, v, b = estado
        hijos = []

        # Posibles tripulaciones en el bote: (pacificos, verdugos)
        # Capacidad del bote: minimo 1 persona, maximo 2 personas
        movimientos = [(1, 0), (2, 0), (0, 1), (0, 2), (1, 1)]

        for p_mov, v_mov in movimientos:
            if b == 1:  # Bote en la izquierda -> cruza a la derecha
                nuevo_p = p - p_mov
                nuevo_v = v - v_mov
                nuevo_b = 0
            else:  # Bote en la derecha -> cruza a la izquierda
                nuevo_p = p + p_mov
                nuevo_v = v + v_mov
                nuevo_b = 1

            nuevo_estado = [nuevo_p, nuevo_v, nuevo_b]
            if self.es_valido(nuevo_estado):
                hijos.append(nuevo_estado)

        return hijos

    def generar_hijos(self, e):
        """Sobrescribe la funcion de generar hijos para AgenteBuscador."""
        return self.get_hijos(e)

    def obtener_instrucciones(self, camino):
        """
        Convierte una secuencia de estados en instrucciones claras en español para el jugador.
        Ejemplo: "Lleva 1 pacifico y 1 verdugo a la derecha"
                 "Trae 1 pacifico a la izquierda"
        """
        instrucciones = []
        for i in range(len(camino) - 1):
            actual = camino[i]
            siguiente = camino[i + 1]

            p_act, v_act, b_act = actual
            p_sig, v_sig, b_sig = siguiente

            if b_act == 1 and b_sig == 0:
                p_mov = p_act - p_sig
                v_mov = v_act - v_sig
                verbo = "Lleva"
                direccion = "a la derecha"
            else:
                p_mov = p_sig - p_act
                v_mov = v_sig - v_act
                verbo = "Trae"
                direccion = "a la izquierda"

            partes = []
            if p_mov > 0:
                partes.append(f"{p_mov} pacifico" if p_mov == 1 else f"{p_mov} pacificos")
            if v_mov > 0:
                partes.append(f"{v_mov} verdugo" if v_mov == 1 else f"{v_mov} verdugos")

            pasajeros = " y ".join(partes)
            instruccion = f"{verbo} {pasajeros} {direccion}"
            instrucciones.append(instruccion)

        return instrucciones

    def pasa_aa(self, e):
        """Mantiene compatibilidad con codigo existente si fuera necesario."""
        return self.get_hijos(e)

    def programa(self):
        """
        Implementa el algoritmo de búsqueda (amplitud o profundidad),
        almacena el camino solucion y genera las instrucciones en español.
        """
        estado_inicial = self.get_estado_inicial()
        if estado_inicial is None:
            estado_inicial = [3, 3, 1]

        frontera = [[estado_inicial]]
        visitados = []
        camino_solucion = None

        while frontera:
            if self.tecnica == "profundidad":
                camino = frontera.pop()
            else:  # amplitud (BFS por defecto)
                camino = frontera.pop(0)

            nodo = camino[-1]
            if nodo in visitados:
                continue

            visitados.append(nodo)

            if self.test_objetivo(nodo):
                camino_solucion = camino
                break

            for hijo in self.get_hijos(nodo):
                if hijo not in visitados:
                    aux = deepcopy(camino)
                    aux.append(hijo)
                    frontera.append(aux)

        if camino_solucion:
            instrucciones = self.obtener_instrucciones(camino_solucion)
            self.set_acciones(instrucciones)
            self.acciones = instrucciones
        else:
            instrucciones = ["No se encontró solución"]
            self.set_acciones(instrucciones)
            self.acciones = instrucciones

