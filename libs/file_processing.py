import re
import pandas as pd
import numpy as np

patron = re.compile(
    r"BeesModel_(?P<N>\d+)_.*?_lambda=(?P<lambda>[\d.]+)_.*?_rep=(?P<rep>\d+)_kilombo\.csv$"
)
cols = ["Ticks", "state.bots1", "state.bots2", "state.BotsSeen"]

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
    bots_seen = df["state.BotsSeen"].to_numpy(dtype=np.float64)

    # 3. Encontrar límites de grupos
    unique_ticks, start_idx = np.unique(
        ticks, return_index=True
    )

    # 4. Media y desviación estándar
    sums = np.add.reduceat(bots_seen, start_idx)

    counts = np.diff(
        np.append(start_idx, len(bots_seen))
    )

    means = sums / counts

    sumsq = np.add.reduceat(
        bots_seen * bots_seen, start_idx
    )

    var = (
        sumsq - sums * sums / counts
    ) / np.maximum(counts - 1, 1)

    stds = np.sqrt(np.maximum(var, 0))

    # 5. Primer valor de bots1 y bots2
    bots1 = df["state.bots1"].to_numpy()[start_idx]
    bots2 = df["state.bots2"].to_numpy()[start_idx]

    # 6. DataFrame resultado
    resultado = pd.DataFrame({
        "Ticks": unique_ticks,
        "state.bots1": bots1,
        "state.bots2": bots2,
        "avg state.BotsSeen": means,
        "std state.BotsSeen": stds,
    })

    resultado.to_parquet(parquet_path, index=False)

    return True
