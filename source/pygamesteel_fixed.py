from pathlib import Path
import argparse

import pygame
from PIL import Image


def main():
    parser = argparse.ArgumentParser(description="Lab02 application in Docker")
    parser.add_argument("--frames", type=int, default=60)
    parser.add_argument("--output", default="/tmp/lab05.png")
    args = parser.parse_args()

    if args.frames < 1:
        parser.error("--frames must be positive")

    pygame.display.init()
    pygame.font.init()

    try:
        screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Lab 05 — AppSec")
        font = pygame.font.Font(None, 75)
        text = font.render("Hello appsec world*", True, (0, 255, 0))
        text_rect = text.get_rect(center=(400, 300))
        clock = pygame.time.Clock()
        rendered_frames = 0

        for _ in range(args.frames):
            if any(event.type == pygame.QUIT for event in pygame.event.get()):
                break

            screen.fill((255, 255, 255))
            screen.blit(text, text_rect)
            pygame.display.flip()
            rendered_frames += 1
            clock.tick(60)

        pygame.image.save(screen, args.output)

        preview_path = Path(args.output).with_name(
            Path(args.output).stem + "-preview.png"
        )
        with Image.open(args.output) as image:
            image.thumbnail((400, 300))
            image.save(preview_path)
        print(f"Saved preview: {preview_path}")
        print(f"Rendered frames: {rendered_frames}")
        print(f"Video driver: {pygame.display.get_driver()}")
        print(f"Saved image: {args.output}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
