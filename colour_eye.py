"""
ASCII-Pixel: Convert a video into animated, full-colour ASCII art.
Place your input video (default: eye.mp4) in the same folder and run:
    python colour_eye.py
"""

import argparse
import sys
import cv2
import pygame
import numpy as np


# Dark-to-bright characters. Change this string to alter the ASCII style.
ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def frame_to_ascii(frame, columns, font, chars):
    """Resize a BGR frame and convert each pixel into a coloured character."""
    height, width = frame.shape[:2]

    # Correct for the fact that terminal/font characters are taller than wide.
    cell_w, cell_h = font.size("A")
    rows = max(1, int(columns * height / width * cell_w / cell_h))

    small = cv2.resize(frame, (columns, rows), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    max_index = len(chars) - 1
    brightness_indices = np.clip(
        (gray.astype(np.float32) / 255.0 * max_index).round().astype(int),
        0,
        max_index
    )

    return rgb, brightness_indices, rows


def main():
    parser = argparse.ArgumentParser(description="Play a video as colourful ASCII art.")
    parser.add_argument("--video", default="eye.mp4", help="Input video path (default: eye.mp4)")
    parser.add_argument("--columns", type=int, default=110, help="ASCII character columns")
    parser.add_argument("--font-size", type=int, default=9, help="Character font size")
    parser.add_argument("--fps", type=int, default=30, help="Maximum playback FPS")
    parser.add_argument("--scale", type=float, default=1.0, help="Window scale")
    args = parser.parse_args()

    if args.columns < 20 or args.font_size < 5 or args.fps < 1:
        parser.error("Use columns >= 20, font-size >= 5 and fps >= 1.")

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        print(f"Error: Could not open video: {args.video}")
        print("Put the video in this folder or pass its path with --video.")
        sys.exit(1)

    pygame.init()
    font = pygame.font.SysFont("Consolas", args.font_size, bold=True)
    cell_w, cell_h = font.size("A")

    # Read one frame to calculate the display size.
    ok, first_frame = cap.read()
    if not ok:
        print("Error: The video contains no readable frames.")
        cap.release()
        pygame.quit()
        sys.exit(1)

    rgb, indices, rows = frame_to_ascii(first_frame, args.columns, font, ASCII_CHARS)
    window_w = max(1, int(args.columns * cell_w * args.scale))
    window_h = max(1, int(rows * cell_h * args.scale))
    screen = pygame.display.set_mode((window_w, window_h), pygame.RESIZABLE)
    pygame.display.set_caption("ASCII-Pixel | Pixels to Characters")
    clock = pygame.time.Clock()

    running = True
    paused = False
    current_frame = first_frame

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused

        if not paused:
            if current_frame is None:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, current_frame = cap.read()
                if not ok:
                    running = False
                    continue

            rgb, indices, rows = frame_to_ascii(
                current_frame, args.columns, font, ASCII_CHARS
            )

            # Recalculate height if the video frame dimensions change.
            needed_h = max(1, int(rows * cell_h * args.scale))
            if screen.get_height() != needed_h:
                screen = pygame.display.set_mode(
                    (screen.get_width(), needed_h), pygame.RESIZABLE
                )

            screen.fill((0, 0, 0))
            for y in range(rows):
                for x in range(args.columns):
                    char = ASCII_CHARS[indices[y, x]]
                    colour = tuple(int(v) for v in rgb[y, x])
                    glyph = font.render(char, True, colour)
                    if args.scale != 1.0:
                        glyph = pygame.transform.smoothscale(
                            glyph,
                            (max(1, int(cell_w * args.scale)),
                             max(1, int(cell_h * args.scale)))
                        )
                    screen.blit(
                        glyph,
                        (int(x * cell_w * args.scale),
                         int(y * cell_h * args.scale))
                    )

            pygame.display.flip()
            ok, next_frame = cap.read()
            current_frame = next_frame if ok else None

        clock.tick(args.fps)

    cap.release()
    pygame.quit()


if __name__ == "__main__":
    main()
