import time
import pygame
#Düğümlerin yerlerini belirlemek için oyunu önce müziğe göre biz oynadık. Oynarken basılması gereken zaman aralıklarını ölçmek için yine küçük bir pygame kullandık. Verileri ana dosyaya aktardık.
en, boy = 720, 300


def main():
  pygame.init()
  pygame.font.init()
  screen = pygame.display.set_mode((en, boy))
  pygame.display.set_caption("SPACE / ENTER Timestamp Recorder")
  clock = pygame.time.Clock()
  font = pygame.font.Font(None, 24)

  ilk_basış = None
  son_basış = None
  aralıklar: list[float] = []
  list_zaman: list[float] = []

  def press_func(label: str):
    nonlocal ilk_basış, son_basış
    now = time.monotonic()

    if ilk_basış is None:
      ilk_basış = now
      son_basış = now
      list_zaman.append(0.0)
      print(f"Press #1 [{label}] -> start anchor at 0.00s", flush=True)
      return

    interval = round(now - son_basış, 2)
    time_passed = round(now - ilk_basış, 2)
    son_basış = now

    aralıklar.append(interval)
    list_zaman.append(time_passed)
    print(
        f"Press #{len(list_zaman)} [{label}] -> interval: {interval:.2f}s"
        f" | timestamp: {time_passed:.2f}s",
        flush=True,
    )

  def print_results():
    print(
        "\nIntervals (sec) between presses:", aralıklar, flush=True
    )
    print("beat_time =", list_zaman, flush=True)

  running = True
  while running:
    clock.tick(60)
    since_last = (time.monotonic() - son_basış) if son_basış else 0.0

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        running = False
      elif event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
          running = False
        elif event.key == pygame.K_SPACE:
          press_func("SPACE")
        elif event.key == pygame.K_RETURN:
          press_func("ENTER")
        elif event.key == pygame.K_r:
          ilk_basış = None
          son_basış = None
          aralıklar.clear()
          list_zaman.clear()
          print("Reset recorder.", flush=True)
        elif event.key == pygame.K_p:
          print_results()

    screen.fill((22, 24, 30))
    lines = [
        f"Presses: {len(list_zaman)} | Time since last press: {since_last:.2f}s",
        "SPACE or ENTER = record turn interval | R = reset | P = print lists",
        f"Intervals: {aralıklar[-6:]}",
    ]
    for i, text in enumerate(lines):
      surf = font.render(text, True, (235, 240, 248))
      screen.blit(surf, (24, 36 + i * 38))

    pygame.display.flip()

  print_results()
  pygame.quit()


if __name__ == "__main__":
  main()