import time
import requests
import numpy

PLACES = [
    ('Warszawa', 499, 316),
    ('Gorzów Wielkopolski', 86, 255),
    ('Szczecin', 46, 174),
    ('Gdańsk', 331, 71),
    ('Olsztyn', 457, 138),
    ('Białystok', 646, 206),
    ('Lublin', 614, 429),
    ('Kielce', 473, 479),
    ('Rzeszów', 578, 571),
    ('Wrocław', 209, 451),
    ('Opole', 275, 502),
    ('Katowice', 354, 549),
    ('Bydgoszcz', 283, 213),
    ('Łódź', 387, 376),
    ('Poznań', 199, 296),
    ('Kraków', 423, 571),
    ('Koszalin', 160, 86),
    ('Słupsk', 219, 57),
    ('Łomża', 571, 203),
    ('Piła', 195, 210),
    ('Sieradz', 335, 393),
    ('Wałbrzych', 154, 487)]

for place in PLACES:
    response = requests.get(
        f'https://nominatim.openstreetmap.org/search',
        params={
            'city': place[0],
            'format': 'json',
            'limit': 1},
        headers={
            'User-Agent': 'mapp-application'
        })
    if response.status_code != 200:
        raise RuntimeError(f'Invalid geocoding API response: {response.content} (status: {response.status_code})')

    result = response.json()

    lat = result[0]['lat']
    lon = result[0]['lon']

    print(f'({place[0]}){place[1]}, {place[2]} -> {lat}, {lon}')

    time.sleep(2.0)