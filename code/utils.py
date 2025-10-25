# code/utils.py (update)
import os
import math
import numpy as np
import pandas as pd

def try_read_csv(path):
    # ringan: coba default dan utf-8-sig
    try:
        return pd.read_csv(path, encoding='utf-8', sep=',')
    except Exception:
        return pd.read_csv(path, encoding='utf-8-sig', sep=',')

def load_data(path):
    """
    Load CSV/DF dan return coords numpy array shape (n,2) in order (lat, lon).
    Handles:
      - separate columns 'lat' & 'lon' (or common variants),
      - 'geometry.coordinates' that stores [lon, lat].
    """
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    df = try_read_csv(path)
    cols = [c.lower() for c in df.columns]

    # 1) Jika ada kolom 'lat' & 'lon' (atau variants)
    lat_candidates = [c for c in df.columns if c.lower() in ('lat', 'latitude', 'y')]
    lon_candidates = [c for c in df.columns if c.lower() in ('lon', 'lng', 'longitude', 'x')]

    if lat_candidates and lon_candidates:
        lat_col = lat_candidates[0]
        lon_col = lon_candidates[0]
        lat_ser = pd.to_numeric(df[lat_col], errors='coerce')
        lon_ser = pd.to_numeric(df[lon_col], errors='coerce')
        coords = np.vstack([lat_ser.values, lon_ser.values]).T  # (lat, lon)
        # drop invalid rows
        mask = np.isfinite(coords).all(axis=1)
        coords = coords[mask]
        return coords

    # 2) Jika ada kolom geometry.coordinates (list-like) atau single column with pair
    geom_cols = [c for c in df.columns if 'geometry' in c.lower() or 'coordinates' in c.lower()]
    if geom_cols:
        col = geom_cols[0]
        # values might be strings like "[-77.06, 38.83]" or lists
        parsed = []
        for v in df[col].astype(str).values:
            try:
                # remove whitespace
                s = v.strip()
                # find numbers
                nums = [float(x) for x in __import__('re').findall(r'[-+]?\d*\.\d+|[-+]?\d+', s)]
                if len(nums) >= 2:
                    lon, lat = nums[0], nums[1]
                    parsed.append([lat, lon])  # return (lat, lon)
                else:
                    parsed.append([np.nan, np.nan])
            except Exception:
                parsed.append([np.nan, np.nan])
        coords = np.array(parsed, dtype=float)
        mask = np.isfinite(coords).all(axis=1)
        coords = coords[mask]
        return coords

    # 3) terakhir: coba heuristik cari pair di satu kolom
    for c in df.columns:
        sample = " ".join(df[c].astype(str).head(20).tolist())
        if len(__import__('re').findall(r'[-+]?\d*\.\d+|[-+]?\d+', sample)) >= 2:
            # parse each row like "(lat, lon)" or "lon,lat"
            parsed = []
            for v in df[c].astype(str).values:
                nums = __import__('re').findall(r'[-+]?\d*\.\d+|[-+]?\d+', v)
                if len(nums) >= 2:
                    a, b = float(nums[0]), float(nums[1])
                    # guess order: if a in [-180,180] and b in [-90,90], likely (lon,lat)
                    if -180 <= a <= 180 and -90 <= b <= 90:
                        lon, lat = a, b
                    else:
                        lat, lon = a, b
                    parsed.append([lat, lon])
                else:
                    parsed.append([np.nan, np.nan])
            coords = np.array(parsed, dtype=float)
            coords = coords[np.isfinite(coords).all(axis=1)]
            if coords.size:
                return coords

    raise KeyError(f"Could not detect coordinates columns. CSV columns: {list(df.columns)}")


# Haversine distance (returns kilometers)
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth radius in km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2.0)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def compute_distance_matrix(coords, method='haversine'):
    """
    coords: np.array shape (n,2) in form (lat, lon)
    method: 'haversine' (default) atau 'euclidean' (treats coords as cartesian)
    returns: numpy (n,n) matrix with distances (km if haversine)
    """
    n = len(coords)
    dist = np.zeros((n, n), dtype=float)
    if method == 'haversine':
        for i in range(n):
            lat1, lon1 = coords[i]
            for j in range(i+1, n):
                lat2, lon2 = coords[j]
                d = haversine(lat1, lon1, lat2, lon2)
                dist[i, j] = d
                dist[j, i] = d
    else:  # euclidean on given coords
        for i in range(n):
            for j in range(i+1, n):
                d = math.dist(coords[i], coords[j])
                dist[i, j] = d
                dist[j, i] = d
    return dist

def total_route_distance(route, dist):
    return float(sum(dist[route[i], route[i+1]] for i in range(len(route)-1)))
