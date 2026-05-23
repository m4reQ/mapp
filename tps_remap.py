import time

import numpy
import requests
from scipy.interpolate import RBFInterpolator

PLACES_COORDS = numpy.array([
    [52.2319581, 21.0067249],
    [52.7309926, 15.2400451],
    [53.4301818, 14.5509623],
    [54.3482907, 18.6540233],
    [53.7766839, 20.4765070],
    [53.1323980, 23.1591679],
    [51.2505590, 22.5701022],
    [50.8719903, 20.6310488],
    [50.0374531, 22.0047174],
    [51.1089776, 17.0326689],
    [50.6668184, 17.9236408],
    [50.2598987, 19.0215852],
    [53.1219648, 18.0002529],
    [51.7687323, 19.4569911],
    [52.4082663, 16.9335199],
    [50.0619474, 19.9368564],
    [54.1909200, 16.1770700],
    [54.4649331, 17.0280730],
    [53.1750699, 22.0727551],
    [53.1511324, 16.7380343],
    [51.5942475, 18.7378774],
    [50.7659054, 16.2825424],
])
PLACES_PIXELS = numpy.array([
    [499, 316],
    [86, 255],
    [46, 174],
    [331, 71],
    [457, 138],
    [646, 206],
    [614, 429],
    [473, 479],
    [578, 571],
    [209, 451],
    [275, 502],
    [354, 549],
    [283, 213],
    [387, 376],
    [199, 296],
    [423, 571],
    [160, 86],
    [219, 57],
    [571, 203],
    [195, 210],
    [335, 393],
    [154, 487],
])
X_WARP = RBFInterpolator(PLACES_COORDS, PLACES_PIXELS[:, 0], kernel='thin_plate_spline')
Y_WARP = RBFInterpolator(PLACES_COORDS, PLACES_PIXELS[:, 1], kernel='thin_plate_spline')

response = requests.get('https://danepubliczne.imgw.pl/api/data/synop/')
stations = response.json()
with open('./mapp/assets/location_cache.csv', 'w+', encoding='utf-8') as f:
    for idx, x in enumerate(stations):
        station_name = x['stacja']
        print(f'Doing station: {station_name}')

        response = requests.get(
            f'https://nominatim.openstreetmap.org/search',
            params={
                'q': station_name,
                'format': 'json',
                'limit': 1},
            headers={
                'User-Agent': 'mapp-application'
            })
        result = response.json()

        if len(result) == 0:
            print(f'No data for station {station_name}. Skipping...')
            continue

        lat = result[0]['lat']
        lon = result[0]['lon']
        coord_to_predict = numpy.array([[lat, lon]])

        x_predicted = int(X_WARP(coord_to_predict)[0])
        y_predicted = int(Y_WARP(coord_to_predict)[0])

        f.write(f'{station_name},{x_predicted},{y_predicted}\n')
        print(f'Done {idx + 1} / {len(stations)}')

        time.sleep(2.0)