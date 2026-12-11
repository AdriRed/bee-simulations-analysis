import re
import pandas as pd
import numpy as np
import zipfile
from pathlib import Path

patron = re.compile(
    r"BeesModel_(?P<N>\d+)_.*?_lambda=(?P<lambda>[\d.]+)_.*?_rep=(?P<rep>\d+)_kilombo\.csv$"
)
# Necesitamos Ticks, state.Dancing (para contar estados) y state.BotsSeen (bots vistos)
cols = ["Ticks", "state.Dancing", "state.BotsSeen"]

def process_file(args):
    file, files_destination = args

    m = patron.match(file.name)
    if m is None:
        return False

    nuevo_nombre = (
        f"N={m.group('N')}-"
        f"lambda={m.group('lambda')}-"
        f"rep={m.group('rep')}.parquet"
    )
    parquet_path = files_destination / nuevo_nombre

    # Evitar reprocesar archivos ya existentes
    if parquet_path.exists():
        return True

    # 1. Leer columnas necesarias
    df = pd.read_csv(file, usecols=cols)

    # 2. Ordenar por Ticks
    df = df.sort_values("Ticks", kind="mergesort")

    ticks = df["Ticks"].to_numpy()
    dancing = df["state.Dancing"].to_numpy(dtype=np.int32)
    bots_seen = df["state.BotsSeen"].to_numpy(dtype=np.float64)

    # 3. Encontrar límites de grupos (ticks únicos)
    unique_ticks, start_idx = np.unique(ticks, return_index=True)
    counts = np.diff(np.append(start_idx, len(bots_seen)))

    # 4. Contar bots en estado 1 y 2 por tick
    is_state1 = (dancing == 1).astype(np.int32)
    is_state2 = (dancing == 2).astype(np.int32)

    count1 = np.add.reduceat(is_state1, start_idx)
    count2 = np.add.reduceat(is_state2, start_idx)

    # 5. Media y desviación estándar de BotsSeen (bots vistos)
    sums = np.add.reduceat(bots_seen, start_idx)
    means = sums / counts

    sumsq = np.add.reduceat(bots_seen * bots_seen, start_idx)
    var = (sumsq - sums * sums / counts) / np.maximum(counts - 1, 1)
    stds = np.sqrt(np.maximum(var, 0))

    # 6. DataFrame resultado
    # Las columnas state.bots1 y state.bots2 ahora contienen los TOTALES globales
    # de bots en estado 1 y 2 en cada tick (no los conteos locales).
    resultado = pd.DataFrame({
        "Ticks": unique_ticks,
        "state.bots1": count1,
        "state.bots2": count2,
        "avg state.BotsSeen": means,
        "std state.BotsSeen": stds,
    })

    resultado.to_parquet(parquet_path, index=False)

    return True

def process_zip_member(args):
    """
    args: (zip_path, member_name, parquet_path)
    Lee un CSV dentro de un ZIP, aplica el preprocesamiento y guarda el Parquet.
    """
    zip_path, member_name, parquet_path = args

    # Evitar reprocesar si ya existe
    if parquet_path.exists():
        return True

    # Extraer metadatos del nombre del archivo para validar el patrón
    m = patron.match(Path(member_name).name)
    if m is None:
        return False

    try:
        # Leer directamente del ZIP sin extraer a disco
        with zipfile.ZipFile(zip_path, 'r') as zf:
            with zf.open(member_name) as f:
                df = pd.read_csv(f, usecols=cols, sep=',')
    except Exception as e:
        print(f"[ERROR] Leyendo {member_name} de {zip_path.name}: {e}")
        return False

    # --- PREPROCESAMIENTO (misma lógica que el script corregido) ---
    
    # 1. Ordenar por Ticks
    df = df.sort_values("Ticks", kind="mergesort")

    # 2. Extraer arrays de numpy
    ticks = df["Ticks"].to_numpy()
    dancing = df["state.Dancing"].to_numpy(dtype=np.int32)
    bots_seen = df["state.BotsSeen"].to_numpy(dtype=np.float64)

    # 3. Encontrar límites de grupos (ticks únicos)
    unique_ticks, start_idx = np.unique(ticks, return_index=True)
    counts = np.diff(np.append(start_idx, len(bots_seen)))

    # 4. Contar bots en estado 1 y 2 por tick
    is_state1 = (dancing == 1).astype(np.int32)
    is_state2 = (dancing == 2).astype(np.int32)

    count1 = np.add.reduceat(is_state1, start_idx)
    count2 = np.add.reduceat(is_state2, start_idx)

    # 5. Media y desviación estándar de BotsSeen (bots vistos)
    sums = np.add.reduceat(bots_seen, start_idx)
    means = sums / counts

    sumsq = np.add.reduceat(bots_seen * bots_seen, start_idx)
    var = (sumsq - sums * sums / counts) / np.maximum(counts - 1, 1)
    stds = np.sqrt(np.maximum(var, 0))

    # 6. Crear DataFrame resultado
    resultado = pd.DataFrame({
        "Ticks": unique_ticks,
        "state.bots1": count1,
        "state.bots2": count2,
        "avg state.BotsSeen": means,
        "std state.BotsSeen": stds,
    })

    # 7. Guardar como Parquet
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    resultado.to_parquet(parquet_path, index=False)

    return True