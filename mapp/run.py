import datetime
import dataclasses
import math
import json
from typing import Any, Self
from collections.abc import Callable, Mapping, Sequence
from urllib import request

import pygame

WINDOW_PADDING = 10
LOCATIONS = {
    'Białystok': (646, 206),
    'Bielsko Biała': (356, 599),
    'Chojnice': (255, 146),
    'Częstochowa': (362, 485),
    'Elbląg': (385, 88),
    'Gdańsk': (331, 71),
    'Gorzów': (86, 254),
    'Hel': (339, 39),
    'Jelenia Góra': (114, 469),
    'Kalisz': (286, 372),
    'Kasprowy Wierch': (427, 665),
    'Katowice': (352, 554),
    'Kętrzyn': (519, 100),
    'Kielce': (471, 481),
    'Kłodzko': (180, 527),
    'Koło': (327, 321),
    'Kołobrzeg': (118, 87),
    'Koszalin': (160, 85),
    'Kozienice': (539, 391),
    'Kraków': (427, 572),
    'Krosno': (560, 611),
    'Legnica': (144, 435),
    'Lesko': (602, 635),
    'Leszno': (172, 362),
    'Lębork': (268, 49),
    'Lublin': (613, 432),
    'Łeba': (253, 22),
    'Łódź': (388, 375),
    'Mikołajki': (534, 132),
    'Mława': (450, 213),
    'Nowy Sącz': (480, 620),
    'Olsztyn': (457, 138),
    'Opole': (275, 500),
    'Ostrołęka': (535, 214),
    'Piła': (194, 209),
    'Platforma': (1171, 512),
    'Płock': (405, 284),
    'Poznań': (199, 296),
    'Przemyśl': (633, 598),
    'Racibórz': (295, 568),
    'Resko': (105, 133),
    'Rzeszów': (578, 573),
    'Sandomierz': (557, 497),
    'Siedlce': (589, 321),
    'Słubice': (39, 298),
    'Sulejów': (418, 424),
    'Suwałki': (627, 93),
    'Szczecin': (45, 173),
    'Szczecinek': (194, 144),
    'Śnieżka': (115, 488),
    'Świnoujście': (33, 127),
    'Tarnów': (502, 576),
    'Terespol': (683, 329),
    'Toruń': (325, 226),
    'Ustka': (207, 42),
    'Warszawa': (499, 316),
    'Wieluń': (322, 436),
    'Włodawa': (679, 392),
    'Wrocław': (204, 448),
    'Zakopane': (425, 658),
    'Zamość': (664, 489),
    'Zielona Góra': (99, 347)}

@dataclasses.dataclass(slots=True)
class StationInfo:
    id: int
    name: str
    last_measurement: datetime.datetime
    temperature: float
    wind_speed: float
    wind_direction: float
    humidity: float
    rainfall: float
    pressure: float | None

    @classmethod
    def from_json(cls, json: Mapping[str, Any]) -> Self:
        if (pressure_str := json.get('cisnienie', None)) is not None:
            pressure = float(pressure_str)
        else:
            pressure = None
        return cls(
            id=int(json['id_stacji']),
            name=json['stacja'],
            last_measurement = datetime.datetime \
                .strptime(json['data_pomiaru'], '%Y-%m-%d') \
                .replace(hour=int(json['godzina_pomiaru'])),
            temperature=float(json['temperatura']),
            wind_speed=float(json['predkosc_wiatru']),
            wind_direction=float(json['kierunek_wiatru']),
            humidity=float(json['wilgotnosc_wzgledna']),
            rainfall=float(json['suma_opadu']),
            pressure=pressure)

def fit_content(width: int, height: int, available_width: int, available_height: int) -> tuple[int, int]:
    scale = min(
        available_width / width,
        available_height / height)

    return (
        int(width * scale),
        int(height * scale))

def center_content(width: int, height: int, available_width: int, available_height: int) -> tuple[int, int]:
    return (
        (available_width - width) // 2,
        (available_height - height) // 2)

def draw_clock(time: datetime.datetime, radius: int, text_size: int, font: pygame.Font) -> pygame.Surface:
    padding = 5
    pointer_length = 3
    outer_border_width = 2
    surf = pygame.Surface((radius * 2 + outer_border_width * 2, radius * 2 + padding + font.get_height()))

    radius_small = radius - 4
    clock_center = (radius, radius)

    pygame.draw.aacircle(surf, (255, 255, 255), clock_center, radius, outer_border_width)
    pygame.draw.aacircle(surf, (255, 255, 255), clock_center, radius_small)
    pygame.draw.aacircle(surf, (0, 0, 0), clock_center, 2)

    for i in range(12):
        angle_rad = math.radians(i * 360 / 12)
        
        x_start = radius + radius * math.cos(angle_rad)
        y_start = radius + radius * math.sin(angle_rad)
        
        x_end = radius + (radius - pointer_length) * math.cos(angle_rad)
        y_end = radius + (radius - pointer_length) * math.sin(angle_rad)

        width = 1
        if i % 3 == 0:
            width = 3
        
        pygame.draw.aaline(surf, (0, 0, 0), (x_start, y_start), (x_end, y_end), width)

    draw_clock_hand(
        surf,
        math.radians(time.second * 6 - 90),
        radius,
        radius,
        radius_small,
        1)
    draw_clock_hand(
        surf,
        math.radians(time.minute * 6 + time.second * 0.1 - 90),
        radius,
        radius,
        radius_small,
        2)
    draw_clock_hand(
        surf,
        math.radians(time.hour * 30 - time.minute * 0.5 - 90),
        radius,
        radius,
        radius_small // 2,
        2)

    time_text = font.render(time.strftime('%H:%M:%S'), True, (255, 255, 255))
    surf.blit(
        time_text,
        ((surf.width - time_text.width) // 2, surf.height - time_text.height))
    
    return surf

def draw_clock_hand(surface: pygame.Surface, angle: float, center_x: int, center_y: int, length: int, width: int) -> None:
    pygame.draw.aaline(
        surface,
        (0, 0, 0),
        (center_x, center_y),
        (center_x + length * math.cos(angle), center_y + length * math.sin(angle)),
        width)

def get_data() -> dict[str, StationInfo]:
    res = request.urlopen(
        request.Request(
            url='https://danepubliczne.imgw.pl/api/data/synop/',
            method='GET',
            headers={
                'User-Agent': 'mapp-application',
                'Accept': 'application/json'}))
    content = res.read().decode('utf-8')
    data = json.loads(content)
    return {x['stacja']: StationInfo.from_json(x) for x in data}

def draw_station_info(info: StationInfo, title_font: pygame.Font, font: pygame.Font, alpha: int) -> pygame.Surface:
    gap = 3
    padding = 5
    text_elements = list[pygame.Surface]()
    text_elements.append(title_font.render(f'{info.name} (ID: {info.id})', True, (255, 255, 255)))
    
    if info.pressure is not None:
        pressure_text = f'Ciśnienie: {info.pressure:.1f} hPa'
    else:
        pressure_text = 'Ciśnienie: Brak danych'

    text_lines = [
        f'Ostatni pomiar: {info.last_measurement.strftime('%d.%m.%Y %H:00')}',
        f'Temperatura: {info.temperature:.1f} \u00B0C',
        f'Wiatr: {info.wind_speed:.0f} m/s ({info.wind_direction:.0f}\u00B0)',
        f'Wilgotność: {info.humidity:.1f}%',
        f'Opady: {info.rainfall:.2f} mm/godz',
        pressure_text]
    text_elements.extend(font.render(x, True, (255, 255, 255)) for x in text_lines)

    surf_size = (
        max(text_elements, key=lambda x: x.width).width + padding * 2,
        font.get_height() * len(text_elements) + gap * (len(text_elements) - 1) + padding * 2)
    surf = pygame.Surface(surf_size, pygame.SRCALPHA)
    surf.fill((0, 0, 0, alpha))
    for idx, elem in enumerate(text_elements):
        surf.blit(
            elem,
            (padding, padding + (font.get_height() + gap) * idx))
    
    pygame.draw.rect(surf, (0, 0, 0, 255), surf.get_rect(), width=2)

    return surf

def draw_controls(icon_size: int,
                  icons: Sequence[pygame.Surface],
                  alpha: int,
                  selected_idx: int,
                  on_idx_selected: Callable[[int], None],
                  hit_offset_x: int,
                  hit_offset_y: int) -> pygame.Surface:
    padding = 5
    gap = 3
    surf_size = (
        icon_size + padding * 2 + 10,
        icon_size * len(icons) + padding * 2 + max(len(icons) - 1, 0) * gap + len(icons) * 10)
    surf = pygame.Surface(surf_size, pygame.SRCALPHA)

    pygame.draw.rect(surf, (0, 0, 0, alpha), surf.get_rect(), border_radius=10)

    for idx, icon in enumerate(icons):
        draw_control_button(
            surf,
            icon,
            padding,
            padding + icon_size * idx + idx * gap + idx * 10,
            5,
            (255, 255, 255),
            idx == selected_idx,
            lambda: on_idx_selected(idx),
            hit_offset_x,
            hit_offset_y)

    return surf

def draw_control_button(surf: pygame.Surface,
                        icon: pygame.Surface,
                        offset_x: int,
                        offset_y: int,
                        padding: int,
                        outline_color: tuple[int, int, int] | tuple[int, int, int, int],
                        is_selected: bool,
                        on_clicked: Callable[[], None],
                        hit_offset_x: int,
                        hit_offset_y: int) -> None:
    outline_rect = pygame.Rect(
        offset_x,
        offset_y,
        icon.width + padding * 2,
        icon.height + padding * 2)
    mouse_x, mouse_y = pygame.mouse.get_pos()
    collides = outline_rect.collidepoint(mouse_x + hit_offset_x, mouse_y + hit_offset_y)
    if is_selected or collides:
        pygame.draw.rect(
            surf,
            outline_color,
            outline_rect,
            border_radius=5,
            width=1)
        
    if collides and pygame.mouse.get_just_pressed()[0]:
        on_clicked()

    surf.blit(
        icon,
        (offset_x + padding, offset_y + padding))

def load_control_icon(src: str, icon_size: int) -> pygame.Surface:
    surf = pygame.image.load(src)
    return pygame.transform.smoothscale(
        surf,
        (icon_size, icon_size))

def run() -> None:
    pygame.init()

    window = pygame.display.set_mode((1080, 720), vsync=1)
    pygame.display.set_caption('mapp')

    font_segment = pygame.font.Font('./mapp/assets/Seven Segment.ttf')
    font_normal = pygame.font.SysFont('Consolas', 12, bold=True)
    font_station_info = pygame.font.SysFont('Consolas', 12)
    font_station_info_title = pygame.font.SysFont('Consolas', 14, bold=True)

    map_surface = pygame.image.load('./mapp/assets/map.jpg')
    map_surface = pygame.transform.smoothscale(
        map_surface,
        fit_content(
            map_surface.width,
            map_surface.height,
            window.width - WINDOW_PADDING * 2,
            window.height - WINDOW_PADDING * 2))
    
    sloneczko_size = 150
    radosne_sloneczko = pygame.image.load('./mapp/assets/radosne_sloneczko.png')
    radosne_sloneczko = pygame.transform.smoothscale(
        radosne_sloneczko,
        fit_content(
            radosne_sloneczko.width,
            radosne_sloneczko.height,
            sloneczko_size,
            sloneczko_size))
    
    icon_size = 35
    layers_clear_icon = load_control_icon('./mapp/assets/icons/clear.png', icon_size)
    temperature_icon = load_control_icon('./mapp/assets/icons/temperature.png', icon_size)
    wind_icon = load_control_icon('./mapp/assets/icons/wind.png', icon_size)
    humidity_icon = load_control_icon('./mapp/assets/icons/humidity.png', icon_size)
    rainfall_icon = load_control_icon('./mapp/assets/icons/rainfall.png', icon_size)
    pressure_icon = load_control_icon('./mapp/assets/icons/pressure.png', icon_size)

    wind_arrow = load_control_icon('./mapp/assets/icons/wind_arrow.png', 15)
    
    map_offset = center_content(
        map_surface.width,
        map_surface.height,
        window.width,
        window.height)
    
    locations_data = get_data()

    current_index = 0

    def on_idx_selected(new_idx: int):
        nonlocal current_index

        current_index = new_idx

    is_running = True
    while is_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                is_running = False
        
        pygame.display.flip()

        window.fill((0, 0, 0))
        window.blit(map_surface, map_offset)

        info_shown = False
        for station in locations_data.values():
            img_pos = LOCATIONS.get(station.name)
            if img_pos is None:
                continue

            x_screen = img_pos[0] + map_offset[0]
            y_screen = img_pos[1] + map_offset[1]

            pygame.draw.aacircle(
                window,
                (255, 0, 0),
                (x_screen, y_screen),
                2)

            if current_index == 1:
                max_temp = max(locations_data.values(), key=lambda x: x.temperature).temperature
                min_temp = min(locations_data.values(), key=lambda x: x.temperature).temperature
                weight = (station.temperature - min_temp) / (max_temp - min_temp)

                window.blit(
                    font_normal.render(
                        f'{station.temperature:.1f} \u00B0C',
                        True,
                        (int(pygame.math.smoothstep(0, 255, weight)), 0, int(pygame.math.smoothstep(255, 0, weight)))),
                    (x_screen + 4, y_screen + 4))
            elif current_index == 2:
                wind_text = font_normal.render(
                    f'{station.wind_speed:.0f} m/s',
                    True,
                    (0, 0, 0))
                window.blit(wind_text, (x_screen + 4, y_screen + 4))

                wind_arrow_rotated = pygame.transform.rotate(wind_arrow, station.wind_direction)
                wind_arrow_rotated_rect = wind_arrow_rotated.get_rect()
                wind_arrow_rotated_rect.centerx = x_screen + 4 + wind_text.width + 2 + wind_arrow_rotated.width // 2
                wind_arrow_rotated_rect.centery = y_screen + 4 + wind_text.height // 2
                window.blit(wind_arrow_rotated, wind_arrow_rotated_rect.topleft)
            elif current_index == 3:
                window.blit(
                    font_normal.render(
                        f'{station.humidity:.1f}%',
                        True,
                        (0, 0, 255)),
                    (x_screen + 4, y_screen + 4))
            elif current_index == 4:
                window.blit(
                    font_normal.render(
                        f'{station.rainfall:.2f} mm/godz',
                        True,
                        (109, 96, 247)),
                        (x_screen + 4, y_screen + 4))
            elif current_index == 5:
                if station.pressure is not None:
                    text = f'{station.pressure:.1f} hPa'
                else:
                    text = '-'

                window.blit(
                    font_normal.render(
                        text,
                        True,
                        (0, 0, 0)),
                    (x_screen + 4, y_screen + 4))
            
            mouse_x, mouse_y = pygame.mouse.get_pos()
            dist = math.hypot(mouse_x - x_screen, mouse_y - y_screen)
            if dist < 5 and not info_shown:
                info_shown = True
                info_surf = draw_station_info(
                    station,
                    font_station_info_title,
                    font_station_info,
                    180)
                
                if x_screen - info_surf.width < 0:
                    pos_x = x_screen
                else:
                    pos_x = x_screen - info_surf.width

                if mouse_y + info_surf.height > window.height:
                    pos_y = y_screen - info_surf.height
                else:
                    pos_y = y_screen

                window.blit(
                    info_surf,
                    (pos_x, pos_y))

        clock_surf = draw_clock(datetime.datetime.now(), 50, 24, font_segment)
        window.blit(clock_surf, ((map_offset[0] - clock_surf.width) // 2, WINDOW_PADDING))

        controls_surf = draw_controls(
            icon_size,
            [layers_clear_icon, temperature_icon, wind_icon, humidity_icon, rainfall_icon, pressure_icon],
            128,
            current_index,
            on_idx_selected,
            0,
            0)
        window.blit(
            controls_surf,
            (map_offset[0] + map_surface.width - controls_surf.width - WINDOW_PADDING, map_offset[1] + WINDOW_PADDING))
        
        window.blit(radosne_sloneczko, (window.width - radosne_sloneczko.width - WINDOW_PADDING, WINDOW_PADDING))

    pygame.quit()