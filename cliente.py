# cliente.py
import socket
import json
from datetime import datetime

HOST = '127.0.0.1'
PUERTO = 6000

def enviar_solicitud(accion: str, datos: dict = None) -> dict:
    """Envía una solicitud JSON al servidor y devuelve la respuesta como dict."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((HOST, PUERTO))
        payload = {'accion': accion}
        if datos:
            payload.update(datos)
        sock.sendall(json.dumps(payload).encode('utf-8'))

        respuesta = sock.recv(8192).decode('utf-8')
        return json.loads(respuesta)
    finally:
        sock.close()

def mostrar_menu():
    print("\n=== Sistema de Personal - Restaurante===")
    print("1. Registrar empleado")
    print("2. Asignar turno")
    print("3. Listar empleados con turnos")
    print("4. Buscar empleado por ID")
    print("0. Salir")

def formatear_turno(turno):
    if not turno:
        return "Sin turno asignado"
    return f"{turno['fecha_inicio']} → {turno['fecha_fin']}"

def main():
    while True:
        mostrar_menu()
        opcion = input("\nElige una opción: ").strip()

        try:
            if opcion == '1':
                nombre = input("Nombre del empleado: ").strip()
                cargo = input("Cargo (ej: Mesero, Cocinero): ").strip()
                if not nombre or not cargo:
                    print("Nombre y cargo son obligatorios.")
                    continue
                resp = enviar_solicitud('registrar_empleado', {'nombre': nombre, 'cargo': cargo})
                if resp['status'] == 'ok':
                    emp = resp['empleado']
                    print(f"Empleado registrado: ID {emp['id']} - {emp['nombre']} ({emp['cargo']})")
                else:
                    print(f"Error: {resp['mensaje']}")

            elif opcion == '2':
                try:
                    id_emp = int(input("ID del empleado: "))
                    ini = input("Fecha y hora inicio (YYYY-MM-DD HH:MM): ").strip()
                    fin = input("Fecha y hora fin (YYYY-MM-DD HH:MM): ").strip()
                    datetime.strptime(ini, "%Y-%m-%d %H:%M")
                    datetime.strptime(fin, "%Y-%m-%d %H:%M")
                    if fin <= ini:
                        print("La hora de fin debe ser posterior a la de inicio.")
                        continue
                    resp = enviar_solicitud('asignar_turno', {
                        'id_empleado': id_emp,
                        'fecha_inicio': ini,
                        'fecha_fin': fin
                    })
                    if resp['status'] == 'ok':
                        t = resp['turno']
                        print(f"Turno asignado: ID {t['id']} para empleado {t['id_empleado']}")
                    else:
                        print(f"Error: {resp['mensaje']}")
                except ValueError as e:
                    print("Formato de fecha/hora inválido. Usa: YYYY-MM-DD HH:MM")

            elif opcion == '3':
                resp = enviar_solicitud('listar_empleados')
                if resp['status'] == 'ok':
                    empleados = resp['empleados']
                    if not empleados:
                        print("No hay empleados registrados.")
                    else:
                        print("\nEmpleados y sus turnos:")
                        for e in empleados:
                            print(f"ID {e['id']}: {e['nombre']} ({e['cargo']})")
                            print(f"   → {formatear_turno(e['turno'])}")
                else:
                    print(f"Error: {resp['mensaje']}")

            elif opcion == '4':
                try:
                    id_emp = int(input("Ingresa el ID del empleado: "))
                    resp = enviar_solicitud('buscar_empleado', {'id_empleado': id_emp})
                    if resp['status'] == 'ok':
                        e = resp['empleado']
                        print(f"\nEmpleado encontrado:")
                        print(f"   Nombre: {e['nombre']}")
                        print(f"   Cargo: {e['cargo']}")
                        print(f"   Turno: {formatear_turno(e['turno'])}")
                    else:
                        print(f"{resp['mensaje']}")
                except ValueError:
                    print("ID debe ser un número entero.")

            elif opcion == '0':
                print("¡Hasta luego!")
                break

            else:
                print("Opción no válida.")

        except KeyboardInterrupt:
            print("\n\nSaliendo...")
            break
        except Exception as e:
            print(f"Error de conexión: {e}. ¿Está el servidor encendido?")

if __name__ == '__main__':
    main()