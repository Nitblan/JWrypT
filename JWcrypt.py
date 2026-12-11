#!/usr/bin/env python3
import argparse
import base64
import hashlib
import hmac
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
import signal
from termcolor import colored

BANNER = r"""
     ██╗██╗    ██╗██████╗ ██╗   ██╗██████╗ ████████╗
     ██║██║    ██║██╔══██╗╚██╗ ██╔╝██╔══██╗╚══██╔══╝
     ██║██║ █╗ ██║██████╔╝ ╚████╔╝ ██████╔╝   ██║   
██   ██║██║███╗██║██╔══██╗  ╚██╔╝  ██╔═══╝    ██║   
╚█████╔╝╚███╔███╔╝██║  ██║   ██║   ██║        ██║   
 ╚════╝  ╚══╝╚══╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝        ╚═╝   
        [ JWT Brute-Force Toolkit ]  v2.0
          [   Made By Nitblan   ]
"""

ALGOS = {
    "HS256": hashlib.sha256,
    "HS384": hashlib.sha384,
    "HS512": hashlib.sha512,
}

lock = threading.Lock()
encontrada = threading.Event()
clave_ganadora = [None]


def def_handler(sig, frame):
    print(colored("\n\n[!] Saliendo...", 'red'))
    sys.exit(1)

signal.signal(signal.SIGINT, def_handler)

def b64url_decode(s):
    s += "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s)


def b64url_encode(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def decode_jwt(token):
    partes = token.split(".")
    if len(partes) != 3:
        print("[!] JWT malformado (debe tener 3 partes)")
        sys.exit(1)
    header = json.loads(b64url_decode(partes[0]))
    payload = json.loads(b64url_decode(partes[1]))
    firma = partes[2]
    return header, payload, firma


def mostrar_decode(token):
    header, payload, firma = decode_jwt(token)
    print("\n[+] Header decodificado:")
    print(json.dumps(header, indent=2, ensure_ascii=False))
    print("\n[+] Payload decodificado:")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    print(f"\n[+] Firma real: {firma}")
    print(f"[+] Algoritmo: {header.get('alg')}")


def probar(token, signing_input, firma, alg, palabra):
    if encontrada.is_set():
        return
    digest = hmac.new(palabra.encode(), signing_input, ALGOS[alg]).digest()
    if b64url_encode(digest) == firma:
        with lock:
            if not encontrada.is_set():
                encontrada.set()
                clave_ganadora[0] = palabra
                print(f"\n[+] CLAVE ENCONTRADA: {palabra}")


def fuerza_bruta(token, diccionario, hilos):
    header, payload, firma = decode_jwt(token)
    alg = header.get("alg", "HS256")
    if alg not in ALGOS:
        print(f"[!] Algoritmo no soportado: {alg}")
        sys.exit(1)

    signing_input = f"{token.split('.')[0]}.{token.split('.')[1]}".encode()

    try:
        with open(diccionario, "r", errors="ignore") as f:
            palabras = [l.strip() for l in f if l.strip()]
    except FileNotFoundError:
        print(f"[!] Diccionario no encontrado: {diccionario}")
        sys.exit(1)

    print(f"[*] Algoritmo: {alg}")
    print(f"[*] Palabras en diccionario: {len(palabras)}")
    print(f"[*] Hilos: {hilos}")
    print("[*] Iniciando fuerza bruta...\n")

    with ThreadPoolExecutor(max_workers=hilos) as ex:
        for p in palabras:
            ex.submit(probar, token, signing_input, firma, alg, p)

    return clave_ganadora[0]


def escribir_reporte(token, clave, ruta="jwt_reporte.txt"):
    header, payload, firma = decode_jwt(token)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("REPORTE JWT BRUTE-FORCE\n")
        f.write("=" * 60 + "\n\n")
        f.write("[JWT ENCODEADO]\n")
        f.write(token + "\n\n")
        f.write("[HEADER DECODIFICADO]\n")
        f.write(json.dumps(header, indent=2, ensure_ascii=False) + "\n\n")
        f.write("[PAYLOAD DECODIFICADO]\n")
        f.write(json.dumps(payload, indent=2, ensure_ascii=False) + "\n\n")
        f.write("[FIRMA REAL]\n")
        f.write(firma + "\n\n")
        f.write("[CLAVE ENCONTRADA]\n")
        f.write((clave or "NO ENCONTRADA") + "\n")
    print(f"\n[+] Reporte guardado en: {ruta}")


def main():
    parser = argparse.ArgumentParser(
        description="Validador JWT con fuerza bruta",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=BANNER,
    )
    parser.add_argument("-j", "--jwt", required=True, help="JWT a analizar")
    parser.add_argument("-w", "--wordlist", help="Diccionario para fuerza bruta")
    parser.add_argument("-t", "--threads", type=int, default=10, help="Número de hilos (default 10)")
    args = parser.parse_args()

    print(BANNER)
    mostrar_decode(args.jwt)

    if not args.wordlist:
        print("\n[*] Sin diccionario (-w), solo decode. Nada que crackear.")
        return

    clave = fuerza_bruta(args.jwt, args.wordlist, args.threads)

    if clave:
        escribir_reporte(args.jwt, clave)
    else:
        print("\n[-] Clave no encontrada en el diccionario.")
        escribir_reporte(args.jwt, None)


if __name__ == "__main__":
    main()
