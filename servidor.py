import socket
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

HOST = '127.0.0.1'
PUERTO = 6000
RUTA_EMPLEADOS = 'empleados.json'
RUTA_TURNOS = 'turnos.json'

def cargar_datos(ruta: str) -> list:
    if not os.path.exists(ruta):
        return []
    with open(ruta, 'r', encoding='utf-8') as f:
        return json.load(f)

def guardar_datos(ruta: str, datos: list):
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

def registrar_empleado(nombre: str, cargo: str) -> dict:
    empleados = cargar_datos(RUTA_EMPLEADOS)
    nuevo_id = max((e['id'] for e in empleados), default=0) + 1
    empleado = {
        'id': nuevo_id,
        'nombre': nombre.strip(),
        'cargo': cargo.strip()
    }
    empleados.append(empleado)
    guardar_datos(RUTA_EMPLEADOS, empleados)
    return empleado

def asignar_turno(id_empleado: int, fecha_inicio: str, fecha_fin: str) -> dict:
    empleados = cargar_datos(RUTA_EMPLEADOS)
    if not any(e['id'] == id_empleado for e in empleados):
        raise ValueError(f"Empleado con ID {id_empleado} no existe.")

    turnos = cargar_datos(RUTA_TURNOS)
    turnos = [t for t in turnos if t['id_empleado'] != id_empleado]

    nuevo_id = max((t['id'] for t in turnos), default=0) + 1
    turno = {
        'id': nuevo_id,
        'id_empleado': id_empleado,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin
    }
    turnos.append(turno)
    guardar_datos(RUTA_TURNOS, turnos)
    return turno

def listar_empleados_con_turnos() -> List[Dict]:
    empleados = cargar_datos(RUTA_EMPLEADOS)
    turnos = cargar_datos(RUTA_TURNOS)
    turno_dict = {t['id_empleado']: t for t in turnos}

    resultado = []
    for emp in empleados:
        emp_con_turno = emp.copy()
        emp_con_turno['turno'] = turno_dict.get(emp['id'], None)
        resultado.append(emp_con_turno)
    return resultado

def buscar_empleado_con_turno(id_empleado: int) -> Optional[Dict]:
    empleados = cargar_datos(RUTA_EMPLEADOS)
    turnos = cargar_datos(RUTA_TURNOS)
    
    empleado = next((e for e in empleados if e['id'] == id_empleado), None)
    if not empleado:
        return None
    
    turno = next((t for t in turnos if t['id_empleado'] == id_empleado), None)
    empleado['turno'] = turno
    return empleado

def procesar_solicitud(mensaje: str) -> str:
    try:
        data = json.loads(mensaje)
        accion = data.get('accion')
        
        if accion == 'registrar_empleado':
            emp = registrar_empleado(data['nombre'], data['cargo'])
            return json.dumps({'status': 'ok', 'empleado': emp})
        
        elif accion == 'asignar_turno':
            turno = asignar_turno(
                data['id_empleado'],
                data['fecha_inicio'],
                data['fecha_fin']
            )
            return json.dumps({'status': 'ok', 'turno': turno})
        
        elif accion == 'listar_empleados':
            lista = listar_empleados_con_turnos()
            return json.dumps({'status': 'ok', 'empleados': lista})
        
        elif accion == 'buscar_empleado':
            emp = buscar_empleado_con_turno(data['id_empleado'])
            if emp:
                return json.dumps({'status': 'ok', 'empleado': emp})
            else:
                return json.dumps({'status': 'error', 'mensaje': 'Empleado no encontrado'})
        
        else:
            return json.dumps({'status': 'error', 'mensaje': 'Acción desconocida'})
    
    except Exception as e:
        return json.dumps({'status': 'error', 'mensaje': str(e)})

if __name__ == '__main__':
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PUERTO))
        s.listen()
        print(f"Servidor de restaurante iniciado en {HOST}:{PUERTO}")
        
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"Conexión desde {addr}")
                while True:
                    try:
                        data = conn.recv(4096)
                        if not data:
                            break
                        respuesta = procesar_solicitud(data.decode('utf-8'))
                        conn.sendall(respuesta.encode('utf-8'))
                    except Exception as e:
                        print(f"Error en conexión: {e}")
                        break