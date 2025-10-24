import random
import sys
import pygame
from pygame.locals import *

FPS = 32
frame_size_x = 400
frame_size_y = 600
ground_by = int(frame_size_y * 0.8)

pygame.init()
window_screen = pygame.display.set_mode((frame_size_x, frame_size_y))
pygame.display.set_caption('Astro Man')
fps_controller = pygame.time.Clock()

player_img_path = 'gallery/sprites/astro.png'
background_path = 'gallery/sprites/bg.jpg'
base_path = 'gallery/sprites/base.jpg'
pipe_path = 'gallery/sprites/pipe.png'

game_sprites = {}
game_sounds = {}

game_sprites['background'] = pygame.transform.scale(
    pygame.image.load(background_path).convert(),
    (frame_size_x, frame_size_y)
)

game_sprites['base'] = pygame.transform.scale(
    pygame.image.load(base_path).convert_alpha(),
    (frame_size_x, int(frame_size_y * 0.2))
)

pipe_image = pygame.image.load(pipe_path).convert_alpha()
game_sprites['pipe'] = (
    pygame.transform.rotate(pipe_image, 180),  # Upper pipe
    pipe_image  # Lower pipe
)

game_sprites['player'] = pygame.image.load(player_img_path).convert_alpha()

game_sounds['hit'] = pygame.mixer.Sound('gallery/audio/hit.wav')
game_sounds['point'] = pygame.mixer.Sound('gallery/audio/point.wav')
game_sounds['jump'] = pygame.mixer.Sound('gallery/audio/jump.wav')


def get_pipe():
    pipe_height = game_sprites['pipe'][0].get_height()
    offset = frame_size_y / 3
    y2 = offset + random.randrange(0, int(frame_size_y - game_sprites['base'].get_height() - 1.2 * offset))
    y1 = pipe_height - y2 + offset
    pipe_x = frame_size_x + 10
    return [{'x': pipe_x, 'y': -y1}, {'x': pipe_x, 'y': y2}]


def welcome_screen():
    player_x = int(frame_size_x / 5)
    player_y = int((frame_size_y - game_sprites['player'].get_height()) / 2)
    base_x = 0

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                return

        window_screen.blit(game_sprites['background'], (0, 0))
        window_screen.blit(game_sprites['base'], (base_x, ground_by))
        window_screen.blit(game_sprites['player'], (player_x, player_y))

        welcome_text = pygame.font.SysFont('Impact', 32)
        welcome_surface = welcome_text.render("Astro Man", True, (255, 255, 255))
        welcome_rect = welcome_surface.get_rect(center=(frame_size_x / 2, 32))
        window_screen.blit(welcome_surface, welcome_rect)

        start_text = pygame.font.SysFont('Arial', 20)
        start_surface = start_text.render("Press SPACE or UP to Start", True, (255, 255, 255))
        start_rect = start_surface.get_rect(center=(frame_size_x / 2, frame_size_y - 100))
        window_screen.blit(start_surface, start_rect)

        pygame.display.update()
        fps_controller.tick(FPS)


def game_over_screen(score, high_score):
    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN and (event.key == K_RETURN or event.key == K_UP):
                return

        window_screen.blit(game_sprites['background'], (0, 0))

        font_large = pygame.font.SysFont('Impact', 40)
        font_small = pygame.font.SysFont('Arial', 24)

        game_over_surface = font_large.render("Game Over!", True, (255, 0, 0))
        score_surface = font_small.render(f"Your Score: {score}", True, (255, 255, 255))
        high_score_surface = font_small.render(f"High Score: {high_score}", True, (255, 255, 0))
        continue_surface = font_small.render("Press ENTER or UP to Play Again", True, (255, 255, 255))

        window_screen.blit(game_over_surface, (frame_size_x // 2 - game_over_surface.get_width() // 2, 100))
        window_screen.blit(score_surface, (frame_size_x // 2 - score_surface.get_width() // 2, 170))
        window_screen.blit(high_score_surface, (frame_size_x // 2 - high_score_surface.get_width() // 2, 210))
        window_screen.blit(continue_surface, (frame_size_x // 2 - continue_surface.get_width() // 2, 270))

        pygame.display.update()
        fps_controller.tick(FPS)


def main_game():
    player_x = int(frame_size_x / 5)
    player_y = int(frame_size_y / 2)
    gravity = 1
    max_fall_speed = 10
    jump_velocity = -8
    player_vel_y = 0
    score = 0
    pipe_vel_x = -4
    get_random_pipe = get_pipe

    new_pipe_1 = get_pipe()
    new_pipe_2 = get_pipe()

    upper_pipes = [
        {'x': frame_size_x + 200, 'y': new_pipe_1[0]['y']},
        {'x': frame_size_x + 200 + (frame_size_x / 2), 'y': new_pipe_2[0]['y']}
    ]
    lower_pipes = [
        {'x': frame_size_x + 200, 'y': new_pipe_1[1]['y']},
        {'x': frame_size_x + 200 + (frame_size_x / 2), 'y': new_pipe_2[1]['y']}
    ]

    def is_collide(player_x, player_y, upper_pipes, lower_pipes):
        player_rect = pygame.Rect(player_x, player_y,
                                  game_sprites['player'].get_width(),
                                  game_sprites['player'].get_height())

        if player_y > ground_by - game_sprites['player'].get_height() or player_y < 0:
            return True

        for pipe in upper_pipes:
            pipe_rect = pygame.Rect(pipe['x'], pipe['y'],
                                    game_sprites['pipe'][0].get_width(),
                                    game_sprites['pipe'][0].get_height())
            if player_rect.colliderect(pipe_rect):
                return True
        for pipe in lower_pipes:
            pipe_rect = pygame.Rect(pipe['x'], pipe['y'],
                                    game_sprites['pipe'][1].get_width(),
                                    game_sprites['pipe'][1].get_height())
            if player_rect.colliderect(pipe_rect):
                return True
        return False

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                if player_y > 0:
                    player_vel_y = jump_velocity
                    game_sounds['jump'].play()

        player_vel_y = min(player_vel_y + gravity, max_fall_speed)
        player_y += player_vel_y

        for u_pipe, l_pipe in zip(upper_pipes, lower_pipes): 
            u_pipe['x'] += pipe_vel_x
            l_pipe['x'] += pipe_vel_x

        if len(upper_pipes) > 0 and 0 < upper_pipes[0]['x'] < 5:
            new_pipe = get_random_pipe()
            upper_pipes.append(new_pipe[0])
            lower_pipes.append(new_pipe[1])

        if len(upper_pipes) > 0 and upper_pipes[0]['x'] < -game_sprites['pipe'][0].get_width():
            upper_pipes.pop(0)
            lower_pipes.pop(0)
            score += 1
            game_sounds['point'].play()

        if is_collide(player_x, player_y, upper_pipes, lower_pipes):
            game_sounds['hit'].play()
            return score

        window_screen.blit(game_sprites['background'], (0, 0))
        for u_pipe in upper_pipes:
            window_screen.blit(game_sprites['pipe'][0], (u_pipe['x'], u_pipe['y']))
        for l_pipe in lower_pipes:
            window_screen.blit(game_sprites['pipe'][1], (l_pipe['x'], l_pipe['y']))

        window_screen.blit(game_sprites['base'], (0, ground_by))
        window_screen.blit(game_sprites['player'], (player_x, player_y))

        score_font = pygame.font.SysFont('Impact', 32)
        score_surface = score_font.render(f"Score: {score}", True, (255, 255, 255))
        score_rect = score_surface.get_rect(center=(frame_size_x / 2, 50))
        window_screen.blit(score_surface, score_rect)

        pygame.display.update()
        fps_controller.tick(FPS)


def main():
    high_score = 0

    while True:
        welcome_screen()
        score = main_game()

        if score > high_score:
            high_score = score

        game_over_screen(score, high_score)


if __name__ == "__main__":
    main()
