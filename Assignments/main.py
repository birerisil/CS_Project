import json
import math
import os
import numpy as np
import pygame
import sounddevice as sd

beat_time = [
    0.0, 2.11, 2.52, 2.97, 3.44, 3.91, 4.67, 4.94, 5.16, 5.39, 5.62, 5.86, 6.5,
    6.8, 7.48, 7.72, 9.69, 10.12, 10.61, 11.11, 11.59, 12.36, 12.59, 12.81,
    13.05, 13.28, 13.55, 14.25, 14.5, 15.22, 15.45, 17.33, 17.83, 18.28, 18.77,
    19.22, 19.97, 20.22, 20.45, 20.72, 20.94, 21.2, 21.88, 22.12, 22.88, 23.08,
    25.0, 25.5, 25.97, 26.48, 26.91, 27.66, 27.89, 28.12, 28.36, 28.62, 28.88,
    30.09, 30.33, 30.59, 30.84, 32.75, 33.19, 33.67, 34.19, 34.69, 35.41, 35.64,
    35.86, 36.11, 36.34, 36.59, 37.17, 37.45, 37.7, 37.97, 38.19, 38.47, 40.31,
    40.8, 41.31, 41.81, 42.31, 43.0, 43.3, 43.52, 43.75, 44.0, 44.3, 44.89, 45.16,
    45.8, 46.17, 47.08, 47.58, 48.08, 48.53, 49.0, 49.53, 49.77, 50.03, 50.64,
    50.92, 51.16, 51.45, 51.69, 51.95, 52.59, 52.86, 53.53, 53.8, 54.72, 55.2,
    55.69, 56.2, 56.66, 57.16, 57.61, 58.36, 58.62, 58.91, 59.14, 59.34, 59.61,
    60.8, 61.08, 61.31, 61.58, 63.55, 64.0, 64.42, 64.89, 65.33, 66.09, 66.33,
    66.56, 66.78, 67.03, 67.28, 67.98, 68.25, 68.94, 69.17, 71.05, 71.55, 72.0,
    72.52, 72.97, 73.69, 73.98, 74.25, 74.52, 74.78, 75.11,
]

en, boy = 1040, 720
fps = 60
rate_HZ = 44100

main_dir = os.path.dirname(os.path.abspath(__file__))
music = os.path.join(main_dir, "the_piano.wav")
high_score = os.path.join(main_dir, "highscore.json")
bitiş_zamanı = 84.0

dot_hızı = 185.0
yol_genişlik = 68
line_kalınlık = 9
tolerans = 0.28
input_geçiş_süresi = 0.12#0.12'den azsa çift tıklama olarak algılayıp inputu bağımsız almayacak(başlangıç)
alkış_eşiği = 0.08#Ayarlayacak şekilde tasarlayabiliriz.
alkışlar_arası_süre = 0.14#iki alkış arası


Night_bg = (12, 15, 26)
Night_grid = (22, 28, 46)
Night_card = (19, 24, 40)
Neon_cadr = (56, 189, 248)

yol_dış = (34, 52, 82)
yol_iç = (118, 178, 224)
line_neon = (34, 211, 238)
line_ucu = (186, 248, 255)
waiting_node = (250, 204, 21)
done_node = (74, 222, 128)

button_neon = (14, 165, 233)
buton_aktif_neon = (56, 189, 248)
button_lime = (34, 197, 94)
button_lime_aktif = (74, 222, 128)
button_dark = (30, 38, 62)
button_dark_aktif = (44, 56, 90)

text_bright = (240, 249, 255)
text_dim = (148, 168, 204)
text_on_neon = (8, 18, 30)

error_bg = (28, 10, 18)
error_card = (44, 16, 28)
error_accent = (251, 113, 133)

finish_bg = (10, 24, 32)
finish_card = (16, 38, 50)
finish_accent = (52, 211, 153)

directions = [(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]
score_update = 0.0


def audio_callback(indata, frames, time_info, status):
    global score_update
    if status:
        return
    score = max(float(np.max(np.abs(indata))), float(np.sqrt(np.mean(indata ** 2))) * 1.6)
    if score > score_update:
        score_update = score


def load_highscore() -> int:
    try:
        if os.path.isfile(high_score):
            with open(high_score, "r", encoding="utf-8") as f:
                return int(json.load(f).get("highscore", 0))
    except Exception:
        pass
    return 0


def save_highscore(value: int):
    try:
        with open(high_score, "w", encoding="utf-8") as f:
            json.dump({"highscore": int(value)}, f)
    except Exception:
        pass


def font_used(size: int, bold: bool = False) -> pygame.font.Font:
    matched = pygame.font.match_font("Avenir Next,Helvetica Neue,Arial Rounded MT Bold,Helvetica,Arial", bold=bold)
    return pygame.font.Font(matched, size) if matched else pygame.font.Font(None, size)#değişken font


def draw_nodes(beat_times: list[float], speed: float, end_time: float):
    cleaned = sorted({round(float(t), 3) for t in beat_times if 0.0 < float(t) < end_time})
    times = [0.0] + cleaned
    dir_idx, turn_sign = 0, 1
    pos = np.array([0.0, 0.0], dtype=float)
    nodes = [{"time": times[0], "pos": (0.0, 0.0), "dir_idx": dir_idx, "clapped": True}]
    for i in range(1, len(times)):
        dt = max(0.05, times[i] - times[i - 1])
        dx, dy = directions[dir_idx]
        pos = pos + np.array([dx * speed * dt, dy * speed * dt], dtype=float)
        dir_idx = (dir_idx + turn_sign) % 4
        turn_sign *= -1
        nodes.append({"time": times[i], "pos": (float(pos[0]), float(pos[1])), "dir_idx": dir_idx, "clapped": False})
    if end_time > nodes[-1]["time"]:
        dt = end_time - nodes[-1]["time"]
        dx, dy = directions[dir_idx]
        pos = pos + np.array([dx * speed * dt, dy * speed * dt], dtype=float)
        nodes.append({"time": float(end_time), "pos": (float(pos[0]), float(pos[1])), "dir_idx": dir_idx, "clapped": True})
    return nodes


def position_at_time(nodes, t: float):
    if t <= nodes[0]["time"]:
        return nodes[0]["pos"][0], nodes[0]["pos"][1], nodes[0]["dir_idx"]
    for i in range(len(nodes) - 1):
        n0, n1 = nodes[i], nodes[i + 1]
        if n0["time"] <= t <= n1["time"]:
            alpha = (t - n0["time"]) / max(1e-5, n1["time"] - n0["time"])
            x0, y0 = n0["pos"]
            x1, y1 = n1["pos"]
            return x0 + (x1 - x0) * alpha, y0 + (y1 - y0) * alpha, n0["dir_idx"]
    return nodes[-1]["pos"][0], nodes[-1]["pos"][1], nodes[-1]["dir_idx"]


def draw_road(surface: pygame.Surface, screen_pts: list[tuple[int, int]]):
    if len(screen_pts) < 2:
        return
    half_r = yol_genişlik // 2
    pygame.draw.lines(surface, yol_dış, False, screen_pts, yol_genişlik + 6)
    for pt in screen_pts:
        pygame.draw.circle(surface, yol_dış, pt, half_r + 3)
    pygame.draw.lines(surface, yol_iç, False, screen_pts, yol_genişlik)
    for pt in screen_pts:
        pygame.draw.circle(surface, yol_iç, pt, half_r)


def draw_neon_button(surface, rect, label, font, mouse_pos, base_color, hover_color, text_color=text_bright, rim_color=None):
    hovered = rect.collidepoint(mouse_pos)
    pygame.draw.rect(surface, hover_color if hovered else base_color, rect, border_radius=16)
    if rim_color:
        pygame.draw.rect(surface, rim_color, rect, width=1, border_radius=16)
    surf = font.render(label, True, text_color)
    surface.blit(surf, surf.get_rect(center=rect.center))


def main():
    global score_update
    pygame.init()
    pygame.font.init()

    mixer_ready = False
    try:
        pygame.mixer.init(frequency=rate_HZ, size=-16, channels=2, buffer=512)
        mixer_ready = True
    except pygame.error:
        pass

    screen = pygame.display.set_mode((en, boy))
    pygame.display.set_caption("Alkış Ritmi")
    clock = pygame.time.Clock()

    title_font = font_used(48, bold=True)
    subtitle_font = font_used(20)
    hud_font = font_used(22, bold=True)
    btn_font = font_used(22, bold=True)
    end_title_font = font_used(44, bold=True)
    small_font = font_used(17)

    wav_sound = None
    wav_loaded = False
    if mixer_ready and os.path.isfile(music):
        try:
            wav_sound = pygame.mixer.Sound(music)
            wav_sound.set_volume(1.0)
            wav_loaded = True
        except pygame.error:
            pass

    stream = None
    try:
        stream = sd.InputStream(samplerate=rate_HZ, blocksize=512, channels=1, dtype="float32", callback=audio_callback)
        stream.start()
    except Exception:
        pass

    highscore = load_highscore()
    clap_threshold = alkış_eşiği
    screen_mode = "menu"
    burn_note = ""
    music_started = False
    song_time = 0.0
    last_trigger_time = -999.0
    last_clap_time = -999.0
    score = 0
    combo = 0
    badge_text = "Dönüşlerde alkışla"
    trail_points = [(0.0, 0.0)]
    dot_x, dot_y, current_dir = 0.0, 0.0, 0
    cam_x, cam_y = 0.0, 0.0

    nodes = draw_nodes(beat_time, dot_hızı, bitiş_zamanı)
    turn_targets = nodes[1:-1]
    finish_pos = nodes[-1]["pos"]
    road_world_pts = [n["pos"] for n in nodes]

    menu_card = pygame.Rect(en // 2 - 240, 140, 480, 420)
    minus_btn = pygame.Rect(menu_card.centerx - 125, 345, 46, 40)
    plus_btn = pygame.Rect(menu_card.centerx + 79, 345, 46, 40)
    start_btn = pygame.Rect(en // 2 - 125, 480, 250, 54)

    end_card = pygame.Rect(en // 2 - 230, boy // 2 - 155, 460, 310)
    retry_btn = pygame.Rect(end_card.centerx - 185, end_card.bottom - 86, 175, 50)
    menu_btn = pygame.Rect(end_card.centerx + 10, end_card.bottom - 86, 175, 50)

    def adjust_threshold(delta: float):
        nonlocal clap_threshold
        clap_threshold = max(0.01, min(0.95, round(clap_threshold + delta, 2)))

    def update_highscore():
        nonlocal highscore
        if score > highscore:
            highscore = score
            save_highscore(highscore)

    def prepare_run():
        nonlocal nodes, turn_targets, finish_pos, road_world_pts
        nonlocal burn_note, music_started, song_time, last_trigger_time
        nonlocal score, combo, badge_text, trail_points, dot_x, dot_y, current_dir, cam_x, cam_y
        if mixer_ready and wav_sound is not None:
            wav_sound.stop()
        nodes = draw_nodes(beat_time, dot_hızı, bitiş_zamanı)
        turn_targets = nodes[1:-1]
        finish_pos = nodes[-1]["pos"]
        road_world_pts = [n["pos"] for n in nodes]
        burn_note = ""
        music_started = False
        song_time = 0.0
        last_trigger_time = -999.0
        score = 0
        combo = 0
        badge_text = "Dönüşlerde alkışla"
        trail_points = [(0.0, 0.0)]
        dot_x, dot_y, current_dir = 0.0, 0.0, 0
        cam_x, cam_y = 0.0, 0.0

    def start_game():
        nonlocal screen_mode, music_started
        prepare_run()
        screen_mode = "playing"
        if mixer_ready and wav_loaded and wav_sound is not None:
            try:
                wav_sound.play(loops=0)
                music_started = True
            except pygame.error:
                pass

    def trigger_burn(reason: str):
        nonlocal screen_mode, burn_note
        if screen_mode != "playing":
            return
        screen_mode = "yandın"
        burn_note = reason
        if mixer_ready and wav_sound is not None:
            wav_sound.stop()
        update_highscore()

    def handle_game_trigger():
        nonlocal last_trigger_time, score, combo, badge_text
        if screen_mode != "playing" or (song_time - last_trigger_time) < input_geçiş_süresi:
            return
        last_trigger_time = song_time
        best_node, best_diff = None, 999.0
        for node in turn_targets:
            if not node["clapped"]:
                diff = abs(song_time - node["time"])
                if diff <= tolerans and diff < best_diff:
                    best_diff, best_node = diff, node
        if best_node is not None:
            best_node["clapped"] = True
            combo += 1
            pts = max(50, int(150 * (1.0 - best_diff / tolerans))) + combo * 10
            score += pts
            badge_text = f"+{pts} puan"
        else:
            combo = 0
            trigger_burn("Dönüş zamanı değilken alkışladın :(")

    running = True
    while running:
        dt = min(clock.tick(fps) / 1000.0, 0.05)
        mouse_pos = pygame.mouse.get_pos()

        peak = score_update
        score_update *= 0.35
        if score_update < 0.002:
            score_update = 0.0

        now_mono = pygame.time.get_ticks() / 1000.0
        clap_detected = peak >= clap_threshold and (now_mono - last_clap_time) >= alkışlar_arası_süre
        if clap_detected:
            last_clap_time = now_mono
            score_update = 0.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if screen_mode == "menu":
                    if start_btn.collidepoint(event.pos):
                        start_game()
                    elif minus_btn.collidepoint(event.pos):
                        adjust_threshold(-0.02)
                    elif plus_btn.collidepoint(event.pos):
                        adjust_threshold(0.02)
                elif screen_mode in ("yandın", "finished"):
                    if retry_btn.collidepoint(event.pos):
                        start_game()
                    elif menu_btn.collidepoint(event.pos):
                        prepare_run()
                        screen_mode = "menu"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_LEFTBRACKET:
                    adjust_threshold(-0.02)
                elif event.key == pygame.K_RIGHTBRACKET:
                    adjust_threshold(0.02)
                elif screen_mode == "playing" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    handle_game_trigger()

        if clap_detected and screen_mode == "playing":
            handle_game_trigger()

        if screen_mode == "playing":
            song_time += dt
            for node in turn_targets:
                if not node["clapped"] and song_time > (node["time"] + tolerans):
                    combo = 0
                    trigger_burn("Dönüş noktasını kaçırdın")
                    break
            if screen_mode == "playing":
                wav_stopped = music_started and song_time > 0.3 and wav_sound is not None and wav_sound.get_num_channels() == 0
                if song_time >= bitiş_zamanı or wav_stopped:
                    song_time = min(song_time, bitiş_zamanı)
                    dot_x, dot_y = finish_pos
                    trail_points.append((dot_x, dot_y))
                    update_highscore()
                    screen_mode = "finished"
                else:
                    dot_x, dot_y, current_dir = position_at_time(nodes, song_time)
                    trail_points.append((dot_x, dot_y))

        if screen_mode == "menu":
            screen.fill(Night_bg)
            pygame.draw.rect(screen, Night_card, menu_card, border_radius=24)
            pygame.draw.rect(screen, Neon_cadr, menu_card, width=2, border_radius=24)

            t_surf = title_font.render("Alkış Ritmi", True, text_bright)
            screen.blit(t_surf, t_surf.get_rect(center=(en // 2, 200)))

            s_surf = subtitle_font.render("Dönüş noktalarında alkışla, kaçırırsan yanarsın.", True, text_dim)
            screen.blit(s_surf, s_surf.get_rect(center=(en // 2, 245)))

            hs_surf = hud_font.render(f"En Yüksek Puan: {highscore}", True, line_neon)
            screen.blit(hs_surf, hs_surf.get_rect(center=(en // 2, 295)))

            th_surf = hud_font.render(f"Alkış Eşiği: {clap_threshold:.2f}", True, text_bright)
            screen.blit(th_surf, th_surf.get_rect(center=(menu_card.centerx, 365)))

            draw_neon_button(screen, minus_btn, "-", btn_font, mouse_pos, button_dark, button_dark_aktif, text_bright, Neon_cadr)
            draw_neon_button(screen, plus_btn, "+", btn_font, mouse_pos, button_dark, button_dark_aktif, text_bright, Neon_cadr)

            meter_w = 240
            meter_x = menu_card.centerx - meter_w // 2
            meter_y = 405
            fill_w = min(meter_w, int((peak / max(0.01, clap_threshold * 1.5)) * meter_w))
            pygame.draw.rect(screen, button_dark, (meter_x, meter_y, meter_w, 12), border_radius=6)
            bar_color = done_node if peak >= clap_threshold else line_neon
            pygame.draw.rect(screen, bar_color, (meter_x, meter_y, fill_w, 12), border_radius=6)

            mic_surf = small_font.render(f"Ses: {peak:.2f}", True, text_dim)
            screen.blit(mic_surf, mic_surf.get_rect(center=(menu_card.centerx, 434)))

            draw_neon_button(screen, start_btn, "Oyuna Başla", btn_font, mouse_pos, button_neon, buton_aktif_neon, text_on_neon)
        elif screen_mode == "yandın":
            screen.fill(error_bg)
            pygame.draw.rect(screen, error_card, end_card, border_radius=24)
            pygame.draw.rect(screen, error_accent, end_card, width=2, border_radius=24)
            t_surf = end_title_font.render("Yandın!", True, error_accent)
            screen.blit(t_surf, t_surf.get_rect(center=(end_card.centerx, end_card.top + 62)))
            n_surf = subtitle_font.render(burn_note, True, text_dim)
            screen.blit(n_surf, n_surf.get_rect(center=(end_card.centerx, end_card.top + 106)))
            s_surf = hud_font.render(f"Puan: {score} - Rekor: {highscore}", True, text_bright)
            screen.blit(s_surf, s_surf.get_rect(center=(end_card.centerx, end_card.top + 154)))
            draw_neon_button(screen, retry_btn, "Tekrar Dene", btn_font, mouse_pos, button_neon, buton_aktif_neon, text_on_neon)
            draw_neon_button(screen, menu_btn, "Ana Menü", btn_font, mouse_pos, button_dark, button_dark_aktif, text_bright, Neon_cadr)
        elif screen_mode == "finished":
            screen.fill(finish_bg)
            pygame.draw.rect(screen, finish_card, end_card, border_radius=24)
            pygame.draw.rect(screen, finish_accent, end_card, width=2, border_radius=24)
            t_surf = end_title_font.render("Harika İş!", True, finish_accent)
            screen.blit(t_surf, t_surf.get_rect(center=(end_card.centerx, end_card.top + 62)))
            s_surf = hud_font.render(f"Puan: {score} - Rekor: {highscore}", True, text_bright)
            screen.blit(s_surf, s_surf.get_rect(center=(end_card.centerx, end_card.top + 122)))
            draw_neon_button(screen, retry_btn, "Tekrar Oyna", btn_font, mouse_pos, button_lime, button_lime_aktif, text_on_neon)
            draw_neon_button(screen, menu_btn, "Ana Menü", btn_font, mouse_pos, button_dark, button_dark_aktif, text_bright, finish_accent)
        else:
            lerp = 1.0 - math.exp(-8.0 * dt)
            cam_x += (dot_x - cam_x) * lerp
            cam_y += (dot_y - cam_y) * lerp
            screen.fill(Night_bg)

            def world_to_screen(wx: float, wy: float) -> tuple[int, int]:
                return int((wx - cam_x) + en * 0.5), int((wy - cam_y) + boy * 0.55)

            step = 72
            for gx in range(int((cam_x - en * 0.65) // step) * step, int((cam_x + en * 0.65) // step) + step, step):
                sx, _ = world_to_screen(gx, 0)
                pygame.draw.line(screen, Night_grid, (sx, 0), (sx, boy), 1)
            for gy in range(int((cam_y - boy * 0.65) // step) * step, int((cam_y + boy * 0.65) // step) + step, step):
                _, sy = world_to_screen(0, gy)
                pygame.draw.line(screen, Night_grid, (0, sy), (en, sy), 1)

            draw_road(screen, [world_to_screen(wx, wy) for wx, wy in road_world_pts])

            for node in turn_targets:
                nx, ny = world_to_screen(node["pos"][0], node["pos"][1])
                if -60 <= nx <= en + 60 and -60 <= ny <= boy + 60:
                    pygame.draw.circle(screen, done_node if node["clapped"] else waiting_node, (nx, ny), 7, width=2)

            if len(trail_points) >= 2:
                line_pts = [world_to_screen(px, py) for px, py in trail_points[-1200:]]
                pygame.draw.lines(screen, line_neon, False, line_pts, line_kalınlık)
                for pt in line_pts:
                    pygame.draw.circle(screen, line_neon, pt, line_kalınlık // 2)

            head_sx, head_sy = world_to_screen(dot_x, dot_y)
            pygame.draw.circle(screen, line_ucu, (head_sx, head_sy), 9)

            pill_rect = pygame.Rect(24, 20, 370, 42)
            pygame.draw.rect(screen, Night_card, pill_rect, border_radius=14)
            pygame.draw.rect(screen, Neon_cadr, pill_rect, width=1, border_radius=14)
            hud_txt = hud_font.render(f"Puan: {score} - {badge_text}", True, text_bright)
            screen.blit(hud_txt, hud_txt.get_rect(midleft=(pill_rect.left + 18, pill_rect.centery)))

            meter_w = 140
            fill_w = min(meter_w, int((peak / max(0.01, clap_threshold * 1.5)) * meter_w))
            pygame.draw.rect(screen, button_dark, (24, boy - 54, meter_w, 10), border_radius=5)
            bar_color = done_node if peak >= clap_threshold else line_neon
            pygame.draw.rect(screen, bar_color, (24, boy - 54, fill_w, 10), border_radius=5)

            th_txt = small_font.render(f"Ses: {peak:.2f} | Eşik: {clap_threshold:.2f} ([ / ])", True, text_dim)
            screen.blit(th_txt, (24, boy - 34))

        pygame.display.flip()

    if stream is not None:
        stream.stop()
        stream.close()
    if mixer_ready and wav_sound is not None:
        wav_sound.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
