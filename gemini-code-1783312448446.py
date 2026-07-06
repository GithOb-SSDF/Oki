#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import socket
import struct
import time
import re
import urllib.request
import json
from datetime import datetime

# DEFINICIÓN EXTENDIDA Y CORREGIDA PARA SOLUCIONAR TRONADAS DE ATRIBUTOS ANSI
try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
    # Inyectar dinámicamente UNDERLINE si la versión de colorama no lo tiene en Style
    if not hasattr(Style, 'UNDERLINE'):
        Style.UNDERLINE = '\033[4m'
except ImportError:
    class Fore:
        BLACK = '\033[30m'; RED = '\033[91m'; GREEN = '\033[92m'; YELLOW = '\033[93m'
        BLUE = '\033[34m'; MAGENTA = '\033[95m'; CYAN = '\033[96m'; WHITE = '\033[97m'
        LIGHTBLACK_EX = '\033[90m'; LIGHTRED_EX = '\033[91m'; LIGHTGREEN_EX = '\033[92m'
        LIGHTYELLOW_EX = '\033[93m'; LIGHTBLUE_EX = '\033[94m'; LIGHTMAGENTA_EX = '\033[95m'
        LIGHTCYAN_EX = '\033[96m'; LIGHTWHITE_EX = '\033[97m'; RESET = '\033[0m'
    class Style:
        BRIGHT = '\033[1m'; UNDERLINE = '\033[4m'; RESET_ALL = '\033[0m'
    class Back:
        BLUE = '\033[44m'; RESET = '\033[49m'

os.system('clear' if os.name == 'posix' else 'cls')

def formatear_colores_minecraft(texto):
    mapa_colores = {
        '0': Fore.BLACK, '1': Fore.BLUE, '2': Fore.GREEN, '3': Fore.CYAN,
        '4': Fore.RED, '5': Fore.MAGENTA, '6': Fore.YELLOW, '7': Fore.WHITE,
        '8': Fore.LIGHTBLACK_EX, '9': Fore.LIGHTBLUE_EX, 'a': Fore.LIGHTGREEN_EX,
        'b': Fore.LIGHTCYAN_EX, 'c': Fore.LIGHTRED_EX, 'd': Fore.LIGHTMAGENTA_EX,
        'e': Fore.LIGHTYELLOW_EX, 'f': Fore.WHITE, 'r': Fore.RESET
    }
    partes = re.split(r'§([0-9a-fk-or])', texto, flags=re.IGNORECASE)
    resultado = ""
    color_actual = Fore.RESET
    for i, parte in enumerate(partes):
        if i % 2 == 1:
            color_actual = mapa_colores.get(parte.lower(), Fore.RESET)
        else:
            resultado += color_actual + parte
    return resultado + Fore.RESET

BANDERA_MEX = f"{Fore.GREEN}§aMé{Fore.WHITE}§fxi{Fore.RED}§4co 🇲🇽"

BANNER = f"""
{Fore.BLUE}╔══════════════════════════════════════════════════════════════════════════════════════════╗
{Fore.BLUE}║{Fore.CYAN}   ███╗   ███╗ ██████╗██████╗ ███████╗ ██████╗ ██████╗  ██████╗ ██████╗ ██████╗       {Fore.BLUE}║
{Fore.BLUE}║{Fore.CYAN}   ████╗ ████║██╔════╝██╔══██╗██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔═══██╗██╔══██╗      {Fore.BLUE}║
{Fore.BLUE}║{Fore.BLUE}   ██╔████╔██║██║     ██████╔╝█████╗  ██║   ██║██████╔╝██║     ██║   ██║██████╔╝      {Fore.BLUE}║
{Fore.BLUE}║{Fore.BLUE}   ██║╚██╔╝██║██║     ██╔══██╗██╔══╝  ██║   ██║██╔══██╗██║     ██║   ██║██╔══██╗      {Fore.BLUE}║
{Fore.BLUE}║{Fore.CYAN}   ██║ ╚═╝ ██║╚██████╗██████╔╝███████╗╚██████╔╝██║  ██║╚██████╗╚██████╔╝██║  ██║      {Fore.BLUE}║
{Fore.BLUE}║{Fore.CYAN}   ╚═╝     ╚═╝ ╚═════╝╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝      {Fore.BLUE}║
{Fore.BLUE}╠══════════════════════════════════════════════════════════════════════════════════════════╣
{Fore.BLUE}║ {Fore.WHITE}MONITORING ZONE: {formatear_colores_minecraft(BANDERA_MEX)}{" " * 52}{Fore.BLUE}║
{Fore.BLUE}╚══════════════════════════════════════════════════════════════════════════════════════════╝
"""

class UltraServerMonitor:
    def __init__(self, target_host, port):
        self.target_host = target_host
        self.port = port
        self.numeric_ip = "Calculando..."
        self.provider = "Escaneando IP..."
        self.provider_url = "N/A"
        
        self.raw_motd = "Desconocido"
        self.version = "Desconocida"
        self.protocol = "Desconocido"
        self.jugadores_count = 0
        self.max_jugadores = 0
        self.api_software = "Buscando..."
        
        self.hora_encendido = "---"
        self.hora_apagado = "---"
        self.ultimo_estado = None 
        
        self.MAGIC = b'\x00\xff\xff\x00\xfe\xfe\xfe\xfe\xfd\xfd\xfd\xfd\x12\x34\x56\x78'

    def detectar_host_por_ip(self):
        try:
            self.numeric_ip = socket.gethostbyname(self.target_host)
        except:
            self.numeric_ip = self.target_host

        try:
            url = f"http://ip-api.com/json/{self.numeric_ip}?fields=status,org,isp"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=3.0) as response:
                res_data = json.loads(response.read().decode())
                if res_data.get("status") == "success":
                    org = res_data.get("org") or res_data.get("isp") or "Hoster Desconocido"
                    self.provider = org
                    org_low = org.lower()
                    if "ovh" in org_low: self.provider_url = "https://www.ovhcloud.com"
                    elif "aternos" in org_low: self.provider_url = "https://aternos.org"
                    elif "shockbyte" in org_low: self.provider_url = "https://shockbyte.com"
                    elif "falix" in org_low: self.provider_url = "https://falixnodes.net"
                    elif "pebble" in org_low: self.provider_url = "https://pebblehost.com"
                    elif "bisect" in org_low: self.provider_url = "https://bisecthosting.com"
                    elif "apex" in org_low: self.provider_url = "https://apexminecrafthosting.com"
                    else:
                        self.provider_url = f"https://www.google.com/search?q={org.replace(' ', '+')}"
        except:
            self.provider = "Local / Proveedor Privado"
            self.provider_url = "N/A"

    def consultar_servidor(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(1.5)
            
            packet = bytearray()
            packet.extend(b'\x01')
            packet.extend(struct.pack('>Q', int(time.time())))
            packet.extend(self.MAGIC)
            packet.extend(b'\x00' * 8)
            
            sock.sendto(bytes(packet), (self.numeric_ip, self.port))
            data, addr = sock.recvfrom(4096)
            sock.close()
            
            hora_mexico = datetime.now().strftime("%I:%M:%S %p (%d/%m/%Y)")
            
            if data and len(data) > 35:
                info_str = data[35:].decode('utf-8', errors='ignore')
                campos = info_str.split(';')
                
                if len(campos) >= 6:
                    antiguo_count = self.jugadores_count
                    
                    self.raw_motd = campos[1]
                    self.protocol = campos[2]
                    self.version = campos[3]
                    
                    if self.protocol in ['45', '46', '47', '48']:
                        self.version = f"{campos[3]} (Protocolo 0.14.x)"
                    elif self.protocol in ['70', '71', '72', '80']:
                        self.version = f"{campos[3]} (Protocolo 0.15.x)"
                        
                    try: self.jugadores_count = int(campos[4])
                    except: self.jugadores_count = 0
                        
                    try: self.max_jugadores = int(campos[5])
                    except: self.max_jugadores = 0
                    
                    info_lower = info_str.lower()
                    if "astral" in info_lower:
                        self.api_software = "Astral API Core (Custom)"
                    elif len(campos) > 7 and campos[7].strip():
                        self.api_software = campos[7]
                    else:
                        self.api_software = "PocketMine-MP / Core Retro"

                    if self.ultimo_estado is not True:
                        self.hora_encendido = hora_mexico
                        self.ultimo_estado = True
                    
                    alerta_cambio = ""
                    if self.ultimo_estado is True and antiguo_count != self.jugadores_count:
                        if self.jugadores_count > antiguo_count:
                            alerta_cambio = f"{Fore.GREEN}[➕ CAMBIO EN VIVO] ¡Un usuario se ha unido al servidor!"
                        else:
                            alerta_cambio = f"{Fore.RED}[➖ CAMBIO EN VIVO] Un usuario ha salido del servidor."
                            
                    return True, alerta_cambio
        except:
            pass
            
        if self.ultimo_estado is True:
            self.hora_apagado = datetime.now().strftime("%I:%M:%S %p (%d/%m/%Y)")
            self.ultimo_estado = False
            
        return False, ""

    def renderizar_ui(self, online, alerta=""):
        os.system('clear' if os.name == 'posix' else 'cls')
        print(BANNER)
        
        print(f"{Fore.BLUE}╔══════════════════════════════════════════════════════════════════════════════════════════╗")
        print(f"{Fore.BLUE}║{Fore.CYAN}{Style.BRIGHT}                            REGISTROS DE RED Y SERVIDORES                                 {Fore.BLUE}║")
        print(f"{Fore.BLUE}╠══════════════════════════════════════════════════════════════════════════════════════════╣")
        
        status_txt = f"{Fore.GREEN}● ONLINE & RESPONDIENDO" if online else f"{Fore.RED}● APAGADO / OFFLINE (TIME OUT)"
        print(f"{Fore.BLUE}║ {Fore.WHITE}🌐 HOST REMOTO:      {Fore.YELLOW}{self.target_host:<65}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.WHITE}🔢 IP NUMÉRICA REAL: {Fore.GREEN}{self.numeric_ip:<65}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.WHITE}🔌 PUERTO REMOTO:    {Fore.GREEN}{self.port:<65}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.WHITE}⚡ ESTADO DEL HOST:  {status_txt:<74}{Fore.BLUE}║")
        
        print(f"{Fore.BLUE}╠══════════════════════════════════════════════════════════════════════════════════════════╣")
        print(f"{Fore.BLUE}║ {Fore.CYAN}🏢 HOSTING ENCONTRADO: {Fore.LIGHTBLUE_EX}{self.provider[:55]:<63}{Fore.BLUE}║")
        # LINEA CORREGIDA PASANDO DE Fore.UNDERLINE A Style.UNDERLINE DE FORMA SEGURA
        print(f"{Fore.BLUE}║ {Fore.CYAN}🔗 WEB DEL PROVEEDOR:  {Style.UNDERLINE}{Fore.LIGHTWHITE_EX}{self.provider_url[:55]:<63}{Style.RESET_ALL}{Fore.BLUE}║")
        
        print(f"{Fore.BLUE}╠══════════════════════════════════════════════════════════════════════════════════════════╣")
        print(f"{Fore.BLUE}║ {Fore.MAGENTA}🇲🇽 REGISTRO DE ALTA (ON):  {Fore.LIGHTGREEN_EX}{self.hora_encendido:<61}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.MAGENTA}🇲🇽 REGISTRO DE BAJA (OFF): {Fore.LIGHTRED_EX}{self.hora_apagado:<61}{Fore.BLUE}║")
        
        print(f"{Fore.BLUE}╠══════════════════════════════════════════════════════════════════════════════════════════╣")
        motd_coloreado = formatear_colores_minecraft(self.raw_motd) if online else f"{Fore.RED}Desconocido"
        
        print(f"{Fore.BLUE}║ {Fore.BLUE}{Style.BRIGHT}⚙️  API / SOFTWARE NÚCLEO: {Fore.CYAN}{self.api_software:<62}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.WHITE}📝 MOTD ACTUAL:            {motd_coloreado:<71}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.WHITE}💿 VERSIÓN DE RED:         {Fore.WHITE}{self.version[:55]:<63}{Fore.BLUE}║")
        print(f"{Fore.BLUE}║ {Fore.WHITE}📶 ID PROTOCOLO INTERNO:   {Fore.LIGHTWHITE_EX}{self.protocol:<63}{Fore.BLUE}║")
        
        contador_en_pantalla = f"{Fore.YELLOW}{self.jugadores_count} / {self.max_jugadores}" if online else f"{Fore.RED}0 / 0"
        print(f"{Fore.BLUE}║ {Fore.WHITE}👥 CANTIDAD DE JUGADORES:  {contador_en_pantalla:<72}{Fore.BLUE}║")
        print(f"{Fore.BLUE}╚══════════════════════════════════════════════════════════════════════════════════════════╝")
        
        if alerta:
            print(f"\n📢 {alerta}")
        else:
            print(f"\n{Fore.LIGHTBLACK_EX}[📡 LIVE STATUS] Monitoreando cambios en los bytes de red por segundo...{Fore.RESET}")

def main():
    default_ip = "15.204.51.206"
    default_port = 16942

    print(f"{Fore.YELLOW}📋 Presiona ENTER para usar los datos por defecto ({default_ip}){Fore.RESET}")
    ip_input = input(f"{Fore.GREEN}[?]{Fore.RESET} IP o Dominio del Servidor: ").strip()
    if not ip_input: ip_input = default_ip

    port_input = input(f"{Fore.GREEN}[?]{Fore.RESET} Puerto: ").strip()
    port = int(port_input) if port_input.isdigit() else default_port

    monitor = UltraServerMonitor(ip_input, port)
    monitor.detectar_host_por_ip()
    
    try:
        while True:
            is_on, log_alerta = monitor.consultar_servidor()
            monitor.renderizar_ui(is_on, log_alerta)
            time.sleep(1.0)
    except KeyboardInterrupt:
        print(f"\n{Fore.GREEN}[✅] Escáner cerrado correctamente.{Fore.RESET}\n")

if __name__ == "__main__":
    main()