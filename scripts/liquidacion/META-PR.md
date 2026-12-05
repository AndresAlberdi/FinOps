# Meta cerrada del PR del generador de liquidación

1. Ningún script modifica nada fuera de `datos/` ni usa verbos de modificación sobre servicios.
2. Sin cifras de facturación, nombres de cliente ni secretos en git.
3. Cualquier dato faltante o fallo de GitHub detiene el script (sin entregas parciales silenciosas).
4. Con el corte de referencia, los conteos de PR y los totales de horas se reproducen.
5. Los cuatro scripts compilan; `gitleaks` sin hallazgos.
