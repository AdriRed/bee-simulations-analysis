import os
import re
import pandas as pd
import numpy as np

def get_q1_from_filename(nom_fitxer):
    """Extreu el valor de q1 del nom del fitxer."""
    base = os.path.basename(nom_fitxer)
    match = re.search(r'q1=(.+?)_q2', base)
    if match:
        try:
            val = match.group(1).lstrip('0')
            if val.startswith('.'): val = '0' + val
            elif val == '': val = '0'
            return float(val)
        except: return None
    return None

def processar_fitxer_unic(nom_fitxer, TICK_LLINDAR):
    try:
        df = pd.read_parquet(
            nom_fitxer,
            sep=',',
            usecols=['Ticks', 'state.bots1', 'state.bots2'],   # only what you need
            dtype={'Ticks': 'int32', 'state.bots1': 'int8', 'state.bots2': 'int8'},
            engine='pyarrow',
        )
    except (FileNotFoundError, pd.errors.ParserError, ValueError):
        return None, None

    df = df[df['Ticks'] > TICK_LLINDAR]
    if df.empty:
        return None, None

    diff = np.abs(df['state.bots1'] - df['state.bots_2']).to_numpy()
    rho = float((counts[1] + counts[2]).mean())
    return diff, rho