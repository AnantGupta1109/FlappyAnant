import pygame
import pygame.font as pyfont
import pygame.mixer as pymixer
import random

# SETUP VARIABLES
SCREEN_WIDTH, SCREEN_HEIGHT = 500, 600
high_score = 0
angle = 0
speed_y = -5
GRAVITY = 0.4
PIPE_SPEED = 5
keypressed = False
JUMP_STRENGTH = 7
score = 0
PIPE_WIDTH = 100
direction = 1
ground_x = 0

def initialize_elements():
    global player,pipe1,pipe2,player_img,pipe1_img,pipe2_img,original_player_img,bg,ground_img
    global score_font,score_text,high_score_text,font5,font10
    global jump_sound, hit_sound, point_sound, swoosh_sound

    bg = pygame.image.load("Images/bg.png").convert()
    bg = pygame.transform.scale(bg, (SCREEN_WIDTH,SCREEN_HEIGHT-50))
    ground_img = pygame.image.load("Images/ground.png").convert()
    ground_img = pygame.transform.scale(ground_img, (600, 55))

    player = pygame.Rect(SCREEN_WIDTH - 350, 225, 50, 50)
    pipe1 = pygame.Rect(1000, -250,75, SCREEN_HEIGHT-100)
    pipe2 = pygame.Rect(1000, 300, 75, SCREEN_HEIGHT-100)
    
    player_img = pygame.image.load("Images/player.png").convert_alpha()
    player_img = pygame.transform.scale(player_img, (60, 60))   
    original_player_img = player_img.copy()  # Store original for rotation

    pipe1_img = pygame.image.load("Images/pipe_down.png").convert_alpha()  
    pipe1_img = pygame.transform.scale(pipe1_img, (PIPE_WIDTH, SCREEN_HEIGHT-100))
    pipe2_img = pygame.image.load("Images/pipe_up.png").convert_alpha()  
    pipe2_img = pygame.transform.scale(pipe2_img, (PIPE_WIDTH, SCREEN_HEIGHT-100))

    font10 = pyfont.SysFont(None, 150)
    font5 = pyfont.SysFont(None, 50)
    score_text = font10.render(f"Score: {score}", True, (255,255,255))
    high_score_text = font5.render(f"High Score: {high_score}", True, (255,255,255))

    jump_sound = pygame.mixer.Sound("Sounds/jump.wav")
    hit_sound = pygame.mixer.Sound("Sounds/hit.wav") 
    point_sound = pygame.mixer.Sound("Sounds/point.wav")
    swoosh_sound = pygame.mixer.Sound("Sounds/swoosh.wav")
    pygame.mixer.music.load("Sounds/music.mp3")
    pygame.mixer.music.play(-1)   # -1 = loop forever

def draw_elements(mode):
    screen.fill((0,0,0)) 
    screen.blit(bg, (0, 0))

    screen.blit(player_img, player.topleft)
    if mode == 0:

        screen.blit(score_text, (250 - score_text.get_rect().width // 2, 60))
        screen.blit(high_score_text, (10,10))
    if mode == 1:
        screen.blit(pipe1_img, pipe1)
        screen.blit(pipe2_img, pipe2)
        screen.blit(score_text, (250 - score_text.get_rect().width // 2, 60))

    global ground_x
    ground_x -= PIPE_SPEED 
    if ground_x <= -90:
        ground_x = 0
    screen.blit(ground_img, (ground_x, 545))

    pygame.display.flip()

def reset_game():
    global score, speed_y, angle, keypressed, direction,player, pipe1, pipe2, score_text,high_score_text,font5,font10,PIPE_SPEED
    previous_score = score
    score = 0
    speed_y = -5
    angle = 0
    keypressed = False
    direction = 1
    player.y = SCREEN_HEIGHT / 2 - 50
    pipe1.x = 1000
    pipe2.x = 1000
    pipe1.y = random.randint(-300, -200)
    pipe2.y = pipe1.y + SCREEN_HEIGHT + 50
    PIPE_SPEED = 5
    score_text = font10.render(str(previous_score), True, (255,255,255))
    high_score_text = font5.render(f"High Score: {high_score}", True, (255,255,255))
    draw_elements(0)

def player_lost(_score):
    pymixer.Sound.play(hit_sound)
    global high_score
    if _score > high_score:
        high_score = _score
    print("Game Over! Your Score:", _score, "High Score:", high_score)


# INITIALIZATION PYGAME
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
initialize_elements()

running = True
while running:
    clock.tick(60)
    reset_game()
    home_screen = True
    game_screen = True

    while home_screen:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                home_screen = False
                game_screen = False
                running = False
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            home_screen = False
            pymixer.Sound.play(swoosh_sound)
        player.y += 1 * direction
        if player.y < (SCREEN_HEIGHT / 2) - 75:
            direction = 1  # Always move down
        elif player.y > (SCREEN_HEIGHT / 2) - 25:
            direction = -1 # Always move up
        player_img = pygame.transform.rotate(original_player_img, angle)
        draw_elements(0)
    # GAME LOOP

    score_text = font10.render(str(score), True, (255,255,255))
    draw_elements(1)
    while game_screen:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_screen = False
                running = False
        
        # PLAYER MOVEMENT
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and not keypressed:
            speed_y = -JUMP_STRENGTH
            keypressed = True
            angle = 30
            pymixer.Sound.play(jump_sound)
        elif not keys[pygame.K_SPACE]:
            keypressed = False
            angle -= 2
            if -2 < angle < 0:
                pygame.time.delay(100)
            if angle < -45:
                angle = -45                
        player_img = pygame.transform.rotate(original_player_img, angle)
        speed_y += GRAVITY
        player.y += speed_y  

        # PIPE MOVEMENT
        pipe1.x -= PIPE_SPEED
        pipe2.x -= PIPE_SPEED
        if pipe1.x < -75:
            score += 1
            pymixer.Sound.play(point_sound)

            score_text = font10.render(str(score), True, (255,255,255))
            if score % 9 == 0:
                PIPE_SPEED += 1
            pipe1.x = SCREEN_WIDTH + 50
            pipe2.x = SCREEN_WIDTH + 50
            pipe1.y = random.randint(-300, -200)
            pipe2.y = pipe1.y + SCREEN_HEIGHT + 50  # maintain gap

        # COLLISION CHECK
        if player.colliderect(pipe1) or player.colliderect(pipe2):
            player_lost(score)
            game_screen = False
        elif player.y > SCREEN_HEIGHT- 110 or player.y < 0:
            player_lost(score)
            game_screen = False
        
        # DRAWING ELEMENTS
        draw_elements(1)

pygame.mixer.music.stop()
pygame.quit()
