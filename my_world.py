import pygame
import math
import numpy as np

# Define constants
d_width = 1290
d_height = 760
resolution = 5
black = (0, 0, 0)
white = (255, 255, 255)
map_init = np.zeros((d_height // resolution, d_width // resolution))
map_init[100//resolution :200//resolution, 300//resolution:400//resolution] = 1

class robot:
    def __init__(self, x, y, theta):
        self.x = x
        self.y = y
        self.theta = theta
        self.body_color = (125, 125, 125)
        self.body_size = 20
        self.heading_length = self.body_size * 1.5
        self.heading_width = self.body_size // 4
        self.heading_color = (255, 0, 0)
        self.v_left_max = 1.0
        self.v_right_max = 1.0

    def draw_robot(self, screen):
        pygame.draw.line(screen, self.heading_color, (self.x, self.y), (self.x + self.heading_length * math.cos(self.theta), self.y - self.heading_length * math.sin(self.theta)), self.heading_width)
        pygame.draw.circle(screen, self.body_color, (self.x, self.y), self.body_size)



    def is_collided(self, x, y):
        if 0 < x < d_width and 0 < y < d_height and map_init[int(y // resolution), int(x // resolution)] == 0:
            return True
        else:
            return False

    def diff_drive(self, v_left, v_right):
        self.v = (v_left + v_right) / 2.0
        self.w = (v_right - v_left) / self.body_size
        self.theta += self.w * 0.1

    def update_position(self):
        x = self.x
        y = self.y
        x += self.v * math.cos(self.theta)
        y -= self.v * math.sin(self.theta)
        return x, y
    
    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            self.diff_drive(self.v_left_max, self.v_right_max)
            x, y = self.update_position()
            if self.is_collided(x, y):
                self.x = x
                self.y = y

        elif keys[pygame.K_DOWN]:
            self.diff_drive(-self.v_left_max, -self.v_right_max)
            x, y = self.update_position()
            if self.is_collided(x, y):
                self.x = x
                self.y = y

        elif keys[pygame.K_LEFT]:
            self.diff_drive(-self.v_left_max, self.v_right_max)

        elif keys[pygame.K_RIGHT] :
            self.diff_drive(self.v_left_max, -self.v_right_max)


def draw_grid(screen):
    screen.fill(white)
    for i in range (0 + resolution, d_width, resolution):
        pygame.draw.line(screen, black , (i, 0), (i, d_height), 1)
    for i in range (0 + resolution, d_height, resolution):
        pygame.draw.line(screen, black , (0, i), (d_width, i), 1)

def update_map(screen):
    draw_grid(screen)
    for i in range(map_init.shape[0]):
        for j in range(map_init.shape[1]):
            if map_init[i, j] == 1:
                pygame.draw.rect(screen, (black), (j * resolution, i * resolution, resolution, resolution))


def main():
    pos_x = 100
    pos_y = 100
    pos_theta = 0
    pygame.init()
    screen = pygame.display.set_mode((d_width, d_height))
    pygame.display.set_caption("Robot Simulation")
    running = True
    robot1 = robot(pos_x, pos_y, pos_theta)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        update_map(screen)
        robot1.move()
        robot1.draw_robot(screen)
        pygame.display.update()
    pygame.quit()


if __name__ == "__main__":
    main()